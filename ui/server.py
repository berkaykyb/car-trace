"""Launch the local Car Trace catalog."""

from __future__ import annotations

import argparse
import hashlib
import json
from contextlib import ExitStack
from html import escape
from pathlib import Path

from nive.assessment import load_method, prepare_catalog, query_truths
from nive.cache import read_feature_cache, select_partition
from nive.data import (
    NIVE1303_SIZES,
    NiveArchive,
    Split,
    catalog_sha256,
    open_nive_archive,
    validate_catalog,
)
from nive.demo import METHODS, DemoCatalog, RunSummary
from nive.errors import CarTraceError
from nive.protocol import read_test_protocol
from nive.reporting import read_evaluation_run
from nive.transforms import fit_center

ASSETS = Path(__file__).resolve().parent
ROOT = ASSETS.parent


def lookup_with_reference(catalog: DemoCatalog, position: int) -> dict[str, str]:
    result = catalog.lookup(position)
    if "error" in result:
        return result
    baseline = catalog.catalogs["A"]
    query = baseline.queries[position]
    # Read the labeled match only after the methods have ranked the gallery.
    reference = next(
        (
            row
            for row in baseline.index.records
            if row.vehicle_id == query.vehicle_id and row.view_code != query.view_code
        ),
        None,
    )
    if reference is None:
        result["reference"] = (
            "<div><h3>Gerçek galeri eşleşmesi</h3><p>Uygun fotoğraf bulunamadı.</p></div>"
        )
        return result
    try:
        photo = catalog._photo(reference, "Doğru aracın galeri fotoğrafı")
    except CarTraceError:
        photo = "<p>Galeri fotoğrafı açılamadı.</p>"
    result["reference"] = (
        f"{photo}<div><h3>Gerçek galeri eşleşmesi</h3>"
        f"<p>Araç {reference.vehicle_id} · Görüntü kodu {escape(reference.view_code)}</p>"
        "<p>Bu eşleşme veri setindeki araç etiketine dayanır.</p></div>"
    )
    return result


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
    metrics = {}
    examples: dict[str, int] = {}
    try:
        for method, catalog in catalogs.items():
            recorded = read_evaluation_run(
                run / f"official-{method}", expected_protocol=protocol.identity
            )
            meta = recorded.metadata
            if (
                meta.method != method
                or meta.transform_id != catalog.index.space.transform_id
                or meta.gallery_id != protocol.inputs["gallery_sha256"]
                or tuple(row.truth for row in recorded.ranks) != query_truths(catalog.queries)
            ):
                return DemoCatalog(archive, catalogs, None)
            metrics[method] = recorded.metrics.micro
            if method == "C":
                for position, row in enumerate(recorded.ranks):
                    if row.rank == 1:
                        examples.setdefault("İlk sırada doğru", position)
                    elif row.rank <= 5:
                        examples.setdefault("İlk beşte doğru", position)
                    else:
                        examples.setdefault("İlk beşin dışında", position)
    except (OSError, CarTraceError):
        return DemoCatalog(archive, catalogs, None)
    summary = RunSummary(run.name, metrics, tuple(examples.items()))
    return DemoCatalog(archive, catalogs, summary)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--final", action="store_true", help="open the official test catalog")
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--train-cache", type=Path)
    parser.add_argument("--run", type=Path)
    parser.add_argument("--protocol-lock", type=Path)
    parser.add_argument("--test-cache", type=Path)
    parser.add_argument("--video", action="store_true", help="open the two-camera video demo")
    parser.add_argument("--port", type=int)
    parser.add_argument("--open", action="store_true", help="open the catalog in the browser")
    args = parser.parse_args()
    if args.video:
        from ui.video_server import launch

        try:
            launch(args.port or 7866, args.open)
        except (CarTraceError, OSError) as exc:
            parser.exit(1, f"Video demosu: {exc}\n")
        return
    if args.final:
        args.archive = args.archive or ROOT / "data/raw/NiVe1303.zip"
        args.train_cache = args.train_cache or ROOT / "artifacts/features/train.npz"
        args.test_cache = args.test_cache or ROOT / "artifacts/features/test.npz"
        args.protocol_lock = args.protocol_lock or ROOT / "configs/experiments/final.yaml"
        args.run = args.run or ROOT / "runs/final-seed-42"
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
        message = "Nihai kataloğu açmak için `python app.py --final --open` çalıştır."
        if all(sources):
            try:
                archive = stack.enter_context(open_nive_archive(args.archive))
                if args.protocol_lock is None:
                    catalog = DemoCatalog.load(archive, args.train_cache, args.run)
                else:
                    catalog = load_final_catalog(
                        archive, args.train_cache, args.test_cache, args.run, args.protocol_lock
                    )
            except (CarTraceError, OSError) as exc:
                message = (
                    "Katalog açılamadı. Arşiv, eğitim önbelleği ve koşu ağırlıklarını kontrol et."
                )
                print(f"Katalog açılamadı ({type(exc).__name__}).")

        with gr.Blocks(title="Car Trace", analytics_enabled=False, fill_width=True) as demo:
            if catalog is None:
                gr.Markdown(f"# Car Trace\n\n{message}")
            else:
                source = catalog
                controls = catalog.controls()
                catalog_label = "Geliştirme kataloğu"
                if args.protocol_lock is not None:
                    catalog_label = "Resmî test kataloğu"
                    controls["summary"] = controls["summary"].replace(
                        "Doğrulama koşusunun tamamı", "Resmî test sonuçları"
                    )

                def lookup(position: int) -> dict[str, str]:
                    return lookup_with_reference(source, position)

                gr.HTML(
                    html_template=(ASSETS / "catalog.html").read_text(encoding="utf-8"),
                    css_template=(ASSETS / "catalog.css").read_text(encoding="utf-8"),
                    js_on_load=(ASSETS / "catalog.js").read_text(encoding="utf-8"),
                    server_functions=[lookup],
                    apply_default_css=False,
                    padding=False,
                    catalog_label=catalog_label,
                    queries=controls["queries"],
                    views=controls["views"],
                    examples=controls["examples"],
                    summary=controls["summary"],
                )
        demo.launch(
            server_name="127.0.0.1",
            server_port=args.port or 7860,
            inbrowser=args.open,
            share=False,
            show_error=False,
            footer_links=[],
            css=(
                "body { margin: 0; background: #f0f5f4; } "
                ".gradio-container { padding: 0 !important; min-height: 100vh; }"
            ),
            ssr_mode=False,
            blocked_paths=[str(Path.cwd()), *(str(path.resolve()) for path in sources if path)],
        )


if __name__ == "__main__":
    main()
