"""Score the selected full-training V2 model on the locked official NiVe1303 catalog."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
from dataclasses import asdict
from pathlib import Path

from nive.assessment import query_truths, rank_catalog
from nive.cache import read_feature_cache, select_partition
from nive.data import NIVE1303_SIZES, Split, catalog_sha256, open_nive_archive, validate_catalog
from nive.errors import CarTraceError
from nive.evaluation import compare_ranks
from nive.protocol import read_test_protocol
from nive.reporting import (
    RunMetadata,
    read_evaluation_run,
    validate_comparison,
    write_evaluation_run,
)
from nive.retrieval import EmbeddingSpace
from nive.transforms import fit_center
from tools.rank1 import FINAL, load_demo, save_json


def evaluate(output: Path) -> None:
    if output.exists():
        raise CarTraceError("Choose a new output directory for V2 evaluation")
    root = Path(__file__).resolve().parents[1]
    model = load_demo(root)
    protocol = read_test_protocol(root / FINAL)
    with open_nive_archive(root / "data/raw/NiVe1303.zip") as archive:
        archive_id = archive.sha256
        catalog = archive.catalog()
        validate_catalog(catalog, expected_sizes=NIVE1303_SIZES)
    train = select_partition(catalog, "train")
    test = select_partition(catalog, "test")
    query = tuple(r for r in test if r.split is Split.QUERY)
    gallery = tuple(r for r in test if r.split is Split.GALLERY)
    features = root / "artifacts/features"
    fit = read_feature_cache(
        features / "train.npz", train, archive_sha256=archive_id, partition="train"
    )
    protocol.verify_inputs(
        archive_sha256=archive_id,
        train_features_sha256=str(fit.manifest["features_sha256"]),
        fit_sha256=catalog_sha256(train),
        query_sha256=catalog_sha256(query),
        gallery_sha256=catalog_sha256(gallery),
    )
    cache = read_feature_cache(
        features / "test.npz", test, archive_sha256=archive_id, partition="test"
    )
    if (
        fit_center(fit.features, train).identity != model.center.identity
        or fit.manifest["encoder"] != model.encoder
        or cache.manifest["encoder"] != model.encoder
    ):
        raise CarTraceError("V2 training center or encoder differs from the verified caches")
    space = EmbeddingSpace("C", f"{model.center.identity}:V2:{model.checkpoint_id}")
    metadata = RunMetadata(
        output.name, protocol.identity, catalog_sha256(gallery), "C", space.transform_id
    )
    rankings = rank_catalog(cache.features, query, gallery, model, space)
    result = write_evaluation_run(output, metadata, query_truths(query), rankings)
    if result != read_evaluation_run(output, expected_protocol=protocol.identity):
        raise CarTraceError("Recorded V2 ranks do not reproduce the evaluation")
    summary: dict[str, object] = {
        "source_base": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True
        ).strip(),
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "lock_sha256": hashlib.sha256((root / "uv.lock").read_bytes()).hexdigest(),
        "inputs": protocol.inputs,
        "test_features_sha256": cache.manifest["features_sha256"],
        "checkpoint_sha256": model.checkpoint_id,
        "metrics": asdict(result.metrics.micro),
    }
    previous = root / "runs/final-seed-42/official-C"
    if previous.exists():
        v1 = read_evaluation_run(previous, expected_protocol=protocol.identity)
        validate_comparison(v1, result)
        summary["v1_transform"] = v1.metadata.transform_id
        summary["paired_rank1"] = asdict(compare_ranks(v1.ranks, result.ranks, k=1))
    save_json(output / "summary.json", summary)
    print(result.metrics.micro)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    try:
        evaluate(parser.parse_args().output)
    except (CarTraceError, OSError) as exc:
        parser.exit(1, f"V2 evaluation: {exc}\n")
