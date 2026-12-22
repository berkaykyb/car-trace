"""Validate NiVe1303, probe OSNet, and inspect recorded experiments."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

import numpy as np

from nive.data import (
    CATALOG_ORDER,
    NIVE1303_SIZES,
    Split,
    catalog_sha256,
    open_nive_archive,
    validate_catalog,
)
from nive.errors import CarTraceError
from nive.evaluation import compare_ranks
from nive.reporting import read_evaluation_run, validate_comparison

DEFAULT_ARCHIVE = Path("data/raw/NiVe1303.zip")
DEFAULT_MODEL = Path("artifacts/models/osnet_ain_x1_0_vehicle_reid.onnx")
DEFAULT_GRID = Path("configs/experiments/grid.yaml")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m nive", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    verify = commands.add_parser("validate-data", help="verify the official NiVe1303 archive")
    verify.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    verify.add_argument("--decode", action="store_true", help="check every JPEG and its CRC")
    probe = commands.add_parser("verify-encoder", help="verify the ONNX and repeat a CPU inference")
    probe.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    sample = commands.add_parser("encode-sample", help="extract a small set of raw OSNet features")
    sample.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    sample.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    sample.add_argument("--split", type=Split, choices=list(Split), default=Split.TRAIN)
    sample.add_argument("--limit", type=int, default=8, help="number of rows to extract (1–128)")
    sample.add_argument("--output", type=Path, help="optional new .npz file for this sample")
    extract = commands.add_parser(
        "extract-features", help="extract or reuse full partition features"
    )
    extract.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    extract.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    extract.add_argument("--partition", choices=("train", "test"), default="train")
    extract.add_argument("--cache", type=Path, help="feature .npz destination")
    extract.add_argument("--requests", type=int, default=4, help="concurrent CPU requests (1–16)")
    verify_cache = commands.add_parser("verify-features", help="validate a cache without inference")
    verify_cache.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    verify_cache.add_argument("--partition", choices=("train", "test"), default="train")
    verify_cache.add_argument("--cache", type=Path, help="feature .npz source")
    report = commands.add_parser("report-run", help="recompute or compare complete run metrics")
    report.add_argument("directory", type=Path)
    report.add_argument("--protocol", help="require this protocol ID")
    report.add_argument("--against", type=Path, help="reference run for a paired comparison")
    report.add_argument("--bootstrap", type=int, default=2000, help="vehicle-level resample count")
    report.add_argument("--seed", type=int, default=42, help="bootstrap RNG seed")
    evaluate = commands.add_parser("evaluate", help="search or score a catalog with A, B, or C")
    evaluate.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    evaluate.add_argument("--train-cache", type=Path, default=Path("artifacts/features/train.npz"))
    evaluate.add_argument("--test-cache", type=Path, default=Path("artifacts/features/test.npz"))
    evaluate.add_argument("--partition", choices=("development", "test"), default="development")
    evaluate.add_argument("--method", choices=("A", "B", "C"), required=True)
    evaluate.add_argument("--checkpoint", type=Path, help="projection checkpoint for method C")
    evaluate.add_argument(
        "--protocol-lock", type=Path, help="approved final lock for the test split"
    )
    evaluate.add_argument("--validation-ids", type=int, default=140)
    evaluate.add_argument("--split-seed", type=int, default=42)
    evaluate.add_argument("--linear", action="store_true", help="development linear projection")
    evaluate.add_argument(
        "--no-center", action="store_true", help="development uncentered projection"
    )
    destination = evaluate.add_mutually_exclusive_group(required=True)
    destination.add_argument("--output", type=Path, help="new scored run directory")
    destination.add_argument("--query-key", help="show the five candidates for one catalog query")
    for command, help_text in (
        ("run-baselines", "run A and B on identity-disjoint development queries"),
        ("train-dev", "train and validate the projection on official train features"),
        ("check-learning", "check that the projection can learn a fixed group of fit images"),
        ("plan-validation", "freeze validation grid inputs and reserve run IDs"),
        ("run-validation", "run all recipes from a frozen validation plan"),
    ):
        development = commands.add_parser(command, help=help_text)
        development.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
        development.add_argument("--cache", type=Path, default=Path("artifacts/features/train.npz"))
        if command != "check-learning":
            development.add_argument("--output", type=Path, required=True)
        if command not in ("plan-validation", "run-validation"):
            development.add_argument("--validation-ids", type=int, default=140)
            development.add_argument("--split-seed", type=int, default=42)
        if command in ("train-dev", "plan-validation", "run-validation"):
            development.add_argument("--grid", type=Path, default=DEFAULT_GRID)
        if command == "run-validation":
            development.add_argument("--plan", type=Path, required=True)
        if command in ("train-dev", "check-learning"):
            development.add_argument("--steps", type=int, default=300)
            development.add_argument("--identities", type=int, default=64)
            development.add_argument("--seed", type=int, default=42)
            development.add_argument("--threads", type=int, default=2)
            development.add_argument("--learning-rate", type=float, default=0.001)
            development.add_argument("--weight-decay", type=float, default=0.001)
            development.add_argument("--temperature", type=float, default=0.07)
        if command == "train-dev":
            development.add_argument("--frames", type=int, default=4)
            development.add_argument("--validation-every", type=int, default=30)
            development.add_argument("--checkpoint-every", type=int, default=30)
            development.add_argument("--resume", type=Path, help="training state from resume.pt")
            development.add_argument("--plan", type=Path, help="frozen validation plan JSON")
            development.add_argument("--run-id", help="run identity from --plan")
            development.add_argument("--linear", action="store_true")
            development.add_argument("--no-center", action="store_true")
            development.add_argument("--avoid-repeat", action="store_true")
        elif command == "check-learning":
            development.set_defaults(
                steps=40, identities=4, frames=2, linear=False, no_center=False, avoid_repeat=True
            )
    return parser


def _validate_data(path: Path, *, decode: bool) -> dict[str, object]:
    with open_nive_archive(path) as archive:
        rows = archive.catalog()
        report = validate_catalog(rows, expected_sizes=NIVE1303_SIZES)
        if decode:
            for row in rows:
                with archive.read_rgb(row):
                    pass
        return {
            "archive_sha256": archive.sha256,
            "catalog_sha256": catalog_sha256(rows),
            "catalog_order": CATALOG_ORDER,
            "decoded_images": len(rows) if decode else 0,
            "excluded_upload_sidecars": archive.upload_sidecar_count,
            **asdict(report),
        }


def _verify_encoder(model_path: Path) -> dict[str, object]:
    from PIL import Image

    from nive.encoder import OsnetEncoder

    encoder = OsnetEncoder(model_path)
    with Image.new("RGB", (256, 256), (17, 53, 91)) as probe:
        first = encoder.encode(probe, image_key="synthetic-rgb")
        repeat = encoder.encode(probe, image_key="synthetic-rgb")
        asynchronous = dict(encoder.encode_many([(0, "synthetic-rgb", probe)], requests=2))[0]
    difference = float(np.max(np.abs(first - repeat)))
    async_difference = float(np.max(np.abs(first - asynchronous)))
    if not np.allclose(first, repeat, atol=1e-6, rtol=1e-5):
        raise CarTraceError("Repeated CPU features are outside the probe tolerance")
    if not np.allclose(first, asynchronous, atol=1e-6, rtol=1e-5):
        raise CarTraceError("Concurrent CPU features are outside the probe tolerance")
    return {
        "image": "synthetic RGB probe",
        "shape": list(first.shape),
        "norm": float(np.linalg.norm(first.astype(np.float64))),
        "repeat_max_abs_difference": difference,
        "async_max_abs_difference": async_difference,
        "encoder": asdict(encoder.profile),
    }


def _encode_sample(
    archive_path: Path, model_path: Path, split: Split, limit: int, output: Path | None
) -> dict[str, object]:
    from nive.encoder import OsnetEncoder

    if not 1 <= limit <= 128:
        raise CarTraceError("Sample limit must be between 1 and 128")
    if output is not None and (output.suffix.lower() != ".npz" or output.exists()):
        raise CarTraceError("Output must be a new .npz file")

    with open_nive_archive(archive_path) as archive:
        catalog = archive.catalog()
        validate_catalog(catalog, expected_sizes=NIVE1303_SIZES)
        selected = [row for row in catalog if row.split is split][:limit]
        encoder = OsnetEncoder(model_path)
        features = []
        for row in selected:
            with archive.read_rgb(row) as image:
                features.append(encoder.encode(image, image_key=row.image_key))
        vectors = np.stack(features)
        norms = np.linalg.norm(vectors.astype(np.float64), axis=1)
        result: dict[str, object] = {
            "archive_sha256": archive.sha256,
            "catalog_sha256": catalog_sha256(catalog),
            "catalog_order": CATALOG_ORDER,
            "split": split.value,
            "shape": list(vectors.shape),
            "minimum_norm": float(norms.min()),
            "encoder": asdict(encoder.profile),
        }
        if output is not None:
            output.parent.mkdir(parents=True, exist_ok=True)
            with output.open("xb") as destination:
                np.savez(
                    destination,
                    X=vectors,
                    names=np.array([row.image_key for row in selected], dtype=np.str_),
                    manifest=np.str_(json.dumps(result, sort_keys=True)),
                )
        return result


def _report_run(
    directory: Path, protocol: str | None, against: Path | None, samples: int, seed: int
) -> dict[str, object]:
    run = read_evaluation_run(directory, expected_protocol=protocol)
    result: dict[str, object] = {"run": asdict(run.metadata), "metrics": asdict(run.metrics)}
    if against is not None:
        base = read_evaluation_run(against, expected_protocol=protocol)
        validate_comparison(base, run)
        result["reference"] = asdict(base.metadata)
        result["comparison"] = {
            f"rank{k}": asdict(
                compare_ranks(base.ranks, run.ranks, k=k, samples=samples, seed=seed)
            )
            for k in (1, 5)
        }
        result["bootstrap"] = {"samples": samples, "seed": seed, "unit": "vehicle"}
    return result


def _features(
    archive_path: Path,
    model_path: Path | None,
    partition: str,
    cache_path: Path | None,
    requests: int = 4,
) -> dict[str, object]:
    from collections.abc import Iterator

    from PIL import Image

    from nive.cache import (
        assemble_features,
        read_feature_cache,
        save_feature_cache,
        select_partition,
    )
    from nive.encoder import OsnetEncoder

    path = cache_path or Path("artifacts/features") / f"{partition}.npz"
    if path.suffix.lower() != ".npz":
        raise CarTraceError("Feature cache must use the .npz extension")
    if not 1 <= requests <= 16:
        raise CarTraceError("Concurrent OpenVINO requests must be between 1 and 16")
    with open_nive_archive(archive_path) as archive:
        catalog = archive.catalog()
        validate_catalog(catalog, expected_sizes=NIVE1303_SIZES)
        records = select_partition(catalog, partition)
        if model_path is None:
            cache = read_feature_cache(
                path, records, archive_sha256=archive.sha256, partition=partition
            )
            return {"status": "verified", **cache.manifest}
        encoder = OsnetEncoder(model_path)
        if path.exists():
            cache = read_feature_cache(
                path,
                records,
                archive_sha256=archive.sha256,
                partition=partition,
                expected_profile=encoder.profile,
            )
            return {"status": "reused", **cache.manifest}

        def read_rows() -> Iterator[tuple[int, str, Image.Image]]:
            for row in records:
                with archive.read_rgb(row) as image:
                    yield row.row_index, row.image_key, image

        matrix = assemble_features(records, encoder.encode_many(read_rows(), requests=requests))
        cache = save_feature_cache(
            path,
            matrix,
            records,
            archive_sha256=archive.sha256,
            partition=partition,
            profile=encoder.profile,
        )
        return {"status": "created", **cache.manifest}


def _evaluate(args: argparse.Namespace) -> dict[str, object]:
    from nive.assessment import evaluate_catalog
    from nive.cache import read_feature_cache, select_partition
    from nive.protocol import read_test_protocol
    from nive.splits import DEVELOPMENT_PROTOCOL, make_development_split
    from nive.transforms import fit_center

    lock = None
    if args.partition == "test":
        if args.protocol_lock is None:
            raise CarTraceError(
                "Test evaluation requires --protocol-lock from the approved final plan"
            )
        if args.linear or args.no_center:
            raise CarTraceError("Test projection options must come from the final protocol lock")
        lock = read_test_protocol(args.protocol_lock)
    elif args.protocol_lock is not None:
        raise CarTraceError("The final protocol lock applies only to the test partition")
    if args.method == "C" and args.checkpoint is None:
        raise CarTraceError("Method C requires --checkpoint")
    if args.method != "C" and (args.checkpoint is not None or args.linear or args.no_center):
        raise CarTraceError("Projection options apply only to method C")

    with open_nive_archive(args.archive) as archive:
        archive_id = archive.sha256
        catalog = archive.catalog()
        validate_catalog(catalog, expected_sizes=NIVE1303_SIZES)
    train_rows = select_partition(catalog, "train")
    train_cache = read_feature_cache(
        args.train_cache, train_rows, archive_sha256=archive_id, partition="train"
    )
    feature_id = str(train_cache.manifest["features_sha256"])
    if lock is None:
        split = make_development_split(
            train_rows, validation_ids=args.validation_ids, seed=args.split_seed
        )
        fit, query, gallery = split.fit, split.query, split.gallery
        cache = train_cache
    else:
        fit = train_rows
        test_rows = select_partition(catalog, "test")
        query = tuple(row for row in test_rows if row.split is Split.QUERY)
        gallery = tuple(row for row in test_rows if row.split is Split.GALLERY)
        lock.verify_inputs(
            archive_sha256=archive_id,
            train_features_sha256=feature_id,
            fit_sha256=catalog_sha256(fit),
            query_sha256=catalog_sha256(query),
            gallery_sha256=catalog_sha256(gallery),
        )
        cache = read_feature_cache(
            args.test_cache, test_rows, archive_sha256=archive_id, partition="test"
        )
        if train_cache.manifest["encoder"] != cache.manifest["encoder"]:
            raise CarTraceError("Training and test caches need the same encoder profile")
    return evaluate_catalog(
        cache.features,
        query,
        gallery,
        fit_center(train_cache.features, fit),
        feature_id=feature_id,
        method=args.method,
        protocol_id=lock.identity if lock is not None else DEVELOPMENT_PROTOCOL,
        output=args.output,
        query_key=args.query_key,
        checkpoint=args.checkpoint,
        center_inputs=lock.projection_center_inputs if lock is not None else not args.no_center,
        linear=lock.projection_linear if lock is not None else args.linear,
        expected_step=lock.projection_steps if lock is not None else None,
    )


def _run_training_command(args: argparse.Namespace) -> dict[str, object]:
    from nive.cache import read_feature_cache, select_partition
    from nive.development import run_development
    from nive.learning_check import check_learning
    from nive.training import TrainingConfig
    from nive.validation_plan import build_validation_plan, confirm_validation_run

    config = None
    if args.command in ("train-dev", "check-learning"):
        config = TrainingConfig(
            steps=args.steps,
            identities=args.identities,
            frames=args.frames,
            seed=args.seed,
            learning_rate=args.learning_rate,
            weight_decay=args.weight_decay,
            temperature=args.temperature,
            threads=args.threads,
            linear=args.linear,
            center_inputs=not args.no_center,
            avoid_repeat=args.avoid_repeat,
        )
    if args.command == "train-dev" and (args.plan is None) != (args.run_id is None):
        raise CarTraceError("Planned training requires both --plan and --run-id")
    with open_nive_archive(args.archive) as archive:
        archive_id = archive.sha256
        catalog = archive.catalog()
        validate_catalog(catalog, expected_sizes=NIVE1303_SIZES)
        train_rows = select_partition(catalog, "train")
        cache = read_feature_cache(
            args.cache, train_rows, archive_sha256=archive_id, partition="train"
        )
    feature_id = str(cache.manifest["features_sha256"])
    if args.command == "plan-validation":
        plan = build_validation_plan(args.grid, archive_id, train_rows, cache)
        document = json.dumps(plan, indent=2, allow_nan=False) + "\n"
        args.output.parent.mkdir(parents=True, exist_ok=True)
        try:
            with args.output.open("x", encoding="utf-8") as handle:
                handle.write(document)
        except FileExistsError as exc:
            raise CarTraceError("Validation plan output exists. Choose a new file") from exc
        return plan
    if args.command == "run-validation":
        from nive.validation_grid import run_validation_grid

        return run_validation_grid(
            args.output,
            args.plan,
            build_validation_plan(args.grid, archive_id, train_rows, cache),
            train_rows,
            cache,
        )
    if args.command == "check-learning":
        assert config is not None
        return check_learning(
            cache.features,
            train_rows,
            config,
            feature_id=feature_id,
            validation_ids=args.validation_ids,
            split_seed=args.split_seed,
        )
    planned_run = None
    if args.command == "train-dev" and args.plan is not None:
        assert config is not None
        planned_run = confirm_validation_run(
            args.plan,
            build_validation_plan(args.grid, archive_id, train_rows, cache),
            args.run_id,
            args.output,
            config,
            {
                "validation_ids": args.validation_ids,
                "split_seed": args.split_seed,
                "validation_every": args.validation_every,
                "checkpoint_every": args.checkpoint_every,
            },
        )
    return run_development(
        args.output,
        cache.features,
        train_rows,
        feature_id=feature_id,
        validation_ids=args.validation_ids,
        split_seed=args.split_seed,
        config=config,
        validation_every=args.validation_every if config is not None else 30,
        checkpoint_every=args.checkpoint_every if config is not None else 30,
        resume_from=args.resume if config is not None else None,
        planned_run=planned_run,
    )


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "validate-data":
            result = _validate_data(args.archive, decode=args.decode)
        elif args.command == "verify-encoder":
            result = _verify_encoder(args.model)
        elif args.command == "encode-sample":
            result = _encode_sample(args.archive, args.model, args.split, args.limit, args.output)
        elif args.command == "extract-features":
            result = _features(args.archive, args.model, args.partition, args.cache, args.requests)
        elif args.command == "verify-features":
            result = _features(args.archive, None, args.partition, args.cache)
        elif args.command == "report-run":
            result = _report_run(
                args.directory, args.protocol, args.against, args.bootstrap, args.seed
            )
        elif args.command == "evaluate":
            result = _evaluate(args)
        else:
            result = _run_training_command(args)
    except (CarTraceError, OSError) as exc:
        print(f"car-trace: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("car-trace: interrupted", file=sys.stderr)
        return 130

    print(json.dumps(result, indent=2, sort_keys=True))
    return int(args.command == "run-validation" and bool(result["failed"]))
