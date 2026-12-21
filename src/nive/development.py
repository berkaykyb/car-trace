"""Run A, B, and optionally train C on a held-out subset of official train."""

from __future__ import annotations

import csv
import hashlib
import json
from collections.abc import Callable
from dataclasses import asdict
from pathlib import Path

import torch

from nive.checkpoint import save_projection
from nive.data import ImageRecord, catalog_sha256
from nive.errors import CarTraceError
from nive.evaluation import Evaluation, QueryTruth, compare_ranks, rank_query, summarize_ranks
from nive.model import ProjectionHead
from nive.reporting import RunMetadata, validate_comparison, write_evaluation_run
from nive.retrieval import (
    Candidate,
    EmbeddingSpace,
    FloatArray,
    GalleryIndex,
    QueryVector,
    normalize_embeddings,
    search,
)
from nive.splits import DEVELOPMENT_PROTOCOL, DevelopmentSplit, make_development_split
from nive.training import TrainingConfig, TrainingStep, project, train_projection
from nive.transforms import baseline_space, fit_center, select_rows


def _write_json(path: Path, records: object) -> None:
    with path.open("x", encoding="utf-8") as handle:
        json.dump(records, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")


def _rank_development(
    features: FloatArray,
    development: DevelopmentSplit,
    transform: Callable[[FloatArray], FloatArray],
    space: EmbeddingSpace,
) -> tuple[tuple[QueryTruth, ...], dict[str, tuple[Candidate, ...]]]:
    gallery_vectors = transform(select_rows(features, development.gallery))
    query_vectors = transform(select_rows(features, development.query))
    gallery = GalleryIndex(gallery_vectors, development.gallery, space)
    truths = tuple(
        QueryTruth(row.image_key, row.vehicle_id, row.view_code) for row in development.query
    )
    rankings = {
        row.image_key: search(QueryVector(vector, space), gallery, row.view_code, k=None)
        for row, vector in zip(development.query, query_vectors, strict=True)
    }
    return truths, rankings


def _measure(
    features: FloatArray,
    development: DevelopmentSplit,
    transform: Callable[[FloatArray], FloatArray],
    space: EmbeddingSpace,
) -> Evaluation:
    truths, rankings = _rank_development(features, development, transform, space)
    return summarize_ranks(
        (rank_query(row, rankings[row.image_key]) for row in truths),
        expected_keys=[row.image_key for row in truths],
    )


def run_development(
    directory: Path,
    training_features: FloatArray,
    training_records: tuple[ImageRecord, ...],
    *,
    feature_id: str,
    validation_ids: int = 140,
    split_seed: int = 42,
    config: TrainingConfig | None = None,
    validation_every: int = 30,
) -> dict[str, object]:
    """Use one fixed development split and never consume the official test cache."""
    if not feature_id.strip() or validation_every < 1:
        raise CarTraceError("Feature identity and a positive validation interval are required")
    if training_features.ndim != 2 or len(training_features) != len(training_records):
        raise CarTraceError("Training cache must contain one matrix row per training record")
    if any(record.row_index != index for index, record in enumerate(training_records)):
        raise CarTraceError("Training cache must match the ordered training catalog")
    split = make_development_split(training_records, validation_ids=validation_ids, seed=split_seed)
    center = fit_center(training_features, split.fit)
    gallery_id = catalog_sha256(split.gallery)
    directory.mkdir(parents=True, exist_ok=False)
    split_manifest = {
        **split.manifest(),
        "seed": split_seed,
        "protocol_id": DEVELOPMENT_PROTOCOL,
        "fit_keys": [row.image_key for row in split.fit],
        "query_keys": [row.image_key for row in split.query],
        "gallery_keys": [row.image_key for row in split.gallery],
    }
    _write_json(directory / "split.json", split_manifest)
    torch.save(
        {"mean": torch.from_numpy(center.mean.copy()), "fit_sha256": center.fit_sha256},
        directory / "fit_center.pt",
    )

    estimates = {}
    for method, transform in (("A", normalize_embeddings), ("B", center.transform)):
        space = baseline_space(method, feature_id, center)
        truths, rankings = _rank_development(training_features, split, transform, space)
        metadata = RunMetadata(method, DEVELOPMENT_PROTOCOL, gallery_id, method, space.transform_id)
        estimates[method] = write_evaluation_run(directory / method, metadata, truths, rankings)
    validate_comparison(estimates["A"], estimates["B"])
    result: dict[str, object] = {
        "protocol_id": DEVELOPMENT_PROTOCOL,
        "fit_rows": len(split.fit),
        "query_rows": len(split.query),
        "gallery_rows": len(split.gallery),
        "methods": {method: asdict(run.metrics) for method, run in estimates.items()},
        "B_minus_A": {
            f"rank{k}": asdict(compare_ranks(estimates["A"].ranks, estimates["B"].ranks, k=k))
            for k in (1, 5)
        },
    }

    if config is not None:
        model_run_id = f"{feature_id}:{center.identity}:C:seed={config.seed}"
        probe_space = EmbeddingSpace("C", f"{model_run_id}:validation")
        checks: list[tuple[int, float, float, float]] = []

        def evaluate_step(step: TrainingStep, model: ProjectionHead) -> None:
            if step.step % validation_every == 0 or step.step == config.steps:
                forecast = _measure(
                    training_features,
                    split,
                    lambda raw: project(model, raw, center, center_inputs=config.center_inputs),
                    probe_space,
                )
                checks.append(
                    (step.step, forecast.micro.rank1, forecast.micro.rank5, forecast.micro.mrr)
                )

        model, trace = train_projection(
            training_features, split.fit, center, config, on_step=evaluate_step
        )
        _write_training_records(directory, trace, checks)
        _write_json(
            directory / "training_config.json",
            {
                **asdict(config),
                "device": "cpu",
                "pytorch": str(torch.__version__),
                "deterministic_algorithms": True,
                "validation_every": validation_every,
            },
        )
        checkpoint = directory / "nive_mlp.pt"
        save_projection(
            checkpoint,
            model,
            center,
            feature_id=feature_id,
            center_inputs=config.center_inputs,
            step=config.steps,
        )
        with checkpoint.open("rb") as handle:
            checkpoint_id = hashlib.file_digest(handle, "sha256").hexdigest()
        space = EmbeddingSpace("C", f"{model_run_id}:{checkpoint_id}")
        truths, rankings = _rank_development(
            training_features,
            split,
            lambda raw: project(model, raw, center, center_inputs=config.center_inputs),
            space,
        )
        metadata = RunMetadata("C", DEVELOPMENT_PROTOCOL, gallery_id, "C", space.transform_id)
        estimates["C"] = write_evaluation_run(directory / "C", metadata, truths, rankings)
        result["methods"] = {method: asdict(run.metrics) for method, run in estimates.items()}
        result["steps"] = len(trace)
        result["first_loss"] = trace[0].loss
        result["last_loss"] = trace[-1].loss
    _write_json(directory / "development.json", result)
    return result


def _write_training_records(
    directory: Path,
    trace: tuple[TrainingStep, ...],
    checks: list[tuple[int, float, float, float]],
) -> None:
    with (directory / "loss.csv").open("x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("step", "loss", "gradient_norm", "repeated_frames"))
        writer.writerows(
            (row.step, row.loss, row.gradient_norm, row.repeated_frames) for row in trace
        )
    with (directory / "validation.csv").open("x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("step", "rank1", "rank5", "mrr"))
        writer.writerows(checks)
