"""Train one approved seed on the full official training partition."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
from dataclasses import asdict
from pathlib import Path

import torch
import yaml  # type: ignore[import-untyped]

from nive.cache import read_feature_cache, select_partition
from nive.checkpoint import save_projection
from nive.data import NIVE1303_SIZES, Split, catalog_sha256, open_nive_archive, validate_catalog
from nive.errors import CarTraceError
from nive.protocol import read_test_protocol
from nive.training import TrainingConfig, train_full_projection


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    path = Path("configs/experiments/final.yaml")
    try:
        protocol = read_test_protocol(path)
        recipe = yaml.safe_load(path.read_bytes())
        selected = recipe["methods"]["selected_C"]
        seed = args.seed if args.seed is not None else recipe["demo"]["seed"]
        if seed not in selected["seeds"]:
            raise CarTraceError("Use a seed listed in the final recipe")
        config = TrainingConfig(**selected["training"], seed=seed)
        if (
            config.steps != protocol.projection_steps
            or config.linear != protocol.projection_linear
            or config.center_inputs != protocol.projection_center_inputs
        ):
            raise CarTraceError("Training and projection settings in the recipe must match")
        lock_sha256 = hashlib.sha256(Path("uv.lock").read_bytes()).hexdigest()
        if lock_sha256 != recipe["source"]["lock_sha256"]:
            raise CarTraceError("uv.lock does not match the final recipe")
        source = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        tree = subprocess.check_output(["git", "rev-parse", "HEAD:src/nive"], text=True).strip()
        dirty = subprocess.check_output(
            ["git", "status", "--porcelain", "--", "src/nive", "uv.lock", str(path)], text=True
        )
        if tree != recipe["source"]["training_source_tree"] or dirty:
            raise CarTraceError("Use the committed training sources and recipe from the final lock")
        with open_nive_archive(Path("data/raw/NiVe1303.zip")) as archive:
            archive_id = archive.sha256
            catalog = archive.catalog()
            validate_catalog(catalog, expected_sizes=NIVE1303_SIZES)
        fit = select_partition(catalog, "train")
        test = select_partition(catalog, "test")
        cache = read_feature_cache(
            Path("artifacts/features/train.npz"), fit, archive_sha256=archive_id, partition="train"
        )
        feature_id = str(cache.manifest["features_sha256"])
        protocol.verify_inputs(
            archive_sha256=archive_id,
            train_features_sha256=feature_id,
            fit_sha256=catalog_sha256(fit),
            query_sha256=catalog_sha256(tuple(row for row in test if row.split is Split.QUERY)),
            gallery_sha256=catalog_sha256(tuple(row for row in test if row.split is Split.GALLERY)),
        )
        output = args.output
        output.mkdir(parents=True, exist_ok=False)
        model, center, trace = train_full_projection(cache.features, fit, config)
        checkpoint = output / "nive_mlp.pt"
        save_projection(
            checkpoint,
            model,
            center,
            feature_id=feature_id,
            center_inputs=config.center_inputs,
            step=config.steps,
        )
        with (output / "loss.csv").open("x", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(asdict(trace[0])))
            writer.writeheader()
            writer.writerows(asdict(row) for row in trace)
        manifest = {
            "source_commit": source,
            "protocol_id": protocol.identity,
            "lock_sha256": lock_sha256,
            "inputs": protocol.inputs,
            "encoder": cache.manifest["encoder"],
            "fit_rows": len(fit),
            "fit_vehicles": len({row.vehicle_id for row in fit}),
            "training": asdict(config),
            "device": "cpu",
            "pytorch": str(torch.__version__),
            "checkpoint_sha256": hashlib.sha256(checkpoint.read_bytes()).hexdigest(),
        }
        (output / "manifest.json").write_text(
            json.dumps(manifest, indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )
        print(f"Completed {len(trace)} steps for seed {seed}: {checkpoint}")
    except (CarTraceError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Final training: {exc}\n")


if __name__ == "__main__":
    main()
