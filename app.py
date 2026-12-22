"""Launch the local Car Trace catalog."""

from __future__ import annotations

import argparse
import hashlib
import json
from contextlib import ExitStack
from pathlib import Path

from nive.assessment import load_method, prepare_catalog
from nive.cache import read_feature_cache, select_partition
from nive.data import (
    NIVE1303_SIZES,
    NiveArchive,
    Split,
    catalog_sha256,
    open_nive_archive,
    validate_catalog,
)
from nive.demo import METHODS, DemoCatalog
from nive.errors import CarTraceError
from nive.protocol import read_test_protocol
from nive.transforms import fit_center

ASSETS = Path(__file__).resolve().parent / "tools" / "demo"


def load_final_catalog(
    archive: NiveArchive, train_cache: Path, test_cache: Path, run: Path, lock: Path
) -> DemoCatalog:
    protocol = read_test_protocol(lock)
    records = archive.catalog()
    validate_catalog(records, expected_sizes=NIVE1303_SIZES)
    train = select_partition(records, "train")
    test = select_partition(records, "test")
    query = tuple(row for row in test if row.split is Split.QUERY)
    gallery = tuple(row for row in test if row.split is Split.GALLERY)
    fit = read_feature_cache(train_cache, train, archive_sha256=archive.sha256, partition="train")
    feature_id = str(fit.manifest["features_sha256"])
    protocol.verify_inputs(
        archive_sha256=archive.sha256,
        train_features_sha256=feature_id,
        fit_sha256=catalog_sha256(train),
        query_sha256=catalog_sha256(query),
        gallery_sha256=catalog_sha256(gallery),
    )
    checkpoint = run / "nive_mlp.pt"
    try:
        manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
        with checkpoint.open("rb") as handle:
            checkpoint_id = hashlib.file_digest(handle, "sha256").hexdigest()
        if (
            manifest["protocol_id"] != protocol.identity
            or manifest["checkpoint_sha256"] != checkpoint_id
        ):
            raise CarTraceError("Checkpoint and final run manifest do not match")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise CarTraceError("Final run manifest or checkpoint is missing or invalid") from exc
    cache = read_feature_cache(test_cache, test, archive_sha256=archive.sha256, partition="test")
    if fit.manifest["encoder"] != cache.manifest["encoder"]:
        raise CarTraceError("Training and test caches need the same encoder profile")
    center = fit_center(fit.features, train)
    catalogs = {}
    for method in METHODS:
        transform, space = load_method(
            center,
            feature_id=feature_id,
            method=method,
            checkpoint=checkpoint,
            expected_step=protocol.projection_steps,
            linear=protocol.projection_linear,
            center_inputs=protocol.projection_center_inputs,
        )
        catalogs[method] = prepare_catalog(cache.features, query, gallery, transform, space)
    return DemoCatalog(archive, catalogs, None)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--train-cache", type=Path)
    parser.add_argument("--run", type=Path)
    parser.add_argument("--protocol-lock", type=Path)
    parser.add_argument("--test-cache", type=Path)
    parser.add_argument("--port", type=int, default=7860)
    args = parser.parse_args()
    sources = (args.archive, args.train_cache, args.run)
    if any(sources) and not all(sources):
        parser.error("--archive, --train-cache ve --run birlikte verilmeli")
    if (args.protocol_lock is None) != (args.test_cache is None) or (
        args.protocol_lock is not None and not all(sources)
    ):
        parser.error("Nihai katalog için --protocol-lock ve --test-cache birlikte verilmeli")

    try:
        import gradio as gr
    except ModuleNotFoundError:
        parser.exit(1, "Demo bağımlılıkları için uv sync --locked --extra demo çalıştır.\n")

    with ExitStack() as stack:
        catalog = None
        message = "Kataloğu açmak için arşiv, eğitim önbelleği ve doğrulama koşusu gerekli."
        if all(sources):
            try:
                archive = stack.enter_context(open_nive_archive(args.archive))
                if args.protocol_lock is None:
                    catalog = DemoCatalog.load(archive, args.train_cache, args.run)
                else:
                    catalog = load_final_catalog(
                        archive, args.train_cache, args.test_cache, args.run, args.protocol_lock
                    )
            except (CarTraceError, OSError):
                message = (
                    "Katalog açılamadı. Arşiv, eğitim önbelleği ve koşu ağırlıklarını kontrol et."
                )

        with gr.Blocks(title="Car Trace", analytics_enabled=False) as demo:
            if catalog is None:
                gr.Markdown(f"# Car Trace\n\n{message}")
            else:
                source = catalog
                controls = catalog.controls()
                catalog_label = "Yerel geliştirme kataloğu"
                if args.protocol_lock is not None:
                    catalog_label = "Nihai model · Resmî test kataloğu"
                    controls["summary"] = ""

                def lookup(position: int) -> dict[str, str]:
                    return source.lookup(position)

                gr.HTML(
                    html_template=(ASSETS / "catalog.html").read_text(encoding="utf-8"),
                    css_template=(ASSETS / "catalog.css").read_text(encoding="utf-8"),
                    js_on_load=(ASSETS / "catalog.js").read_text(encoding="utf-8"),
                    server_functions=[lookup],
                    apply_default_css=False,
                    padding=False,
                    catalog_label=catalog_label,
                    **controls,
                )
        demo.launch(
            server_name="127.0.0.1",
            server_port=args.port,
            share=False,
            show_error=False,
            footer_links=[],
            ssr_mode=False,
            blocked_paths=[str(Path.cwd()), *(str(path.resolve()) for path in sources if path)],
        )


if __name__ == "__main__":
    main()
