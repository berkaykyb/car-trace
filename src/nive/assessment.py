"""Rank catalog queries through the same A/B/C path used in development."""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import asdict
from pathlib import Path

from nive.checkpoint import load_projection
from nive.data import ImageRecord, catalog_sha256
from nive.errors import CarTraceError
from nive.evaluation import QueryTruth
from nive.reporting import RunMetadata, write_evaluation_run
from nive.retrieval import (
    Candidate,
    EmbeddingSpace,
    FloatArray,
    GalleryIndex,
    QueryVector,
    normalize_embeddings,
    search,
)
from nive.training import project
from nive.transforms import FitCenter, baseline_space, select_rows


def rank_catalog(
    features: FloatArray,
    query: tuple[ImageRecord, ...],
    gallery: tuple[ImageRecord, ...],
    transform: Callable[[FloatArray], FloatArray],
    space: EmbeddingSpace,
    *,
    k: int | None = None,
) -> dict[str, tuple[Candidate, ...]]:
    gallery_vectors = transform(select_rows(features, gallery))
    query_vectors = transform(select_rows(features, query))
    index = GalleryIndex(gallery_vectors, gallery, space)
    return {
        row.image_key: search(QueryVector(vector, space), index, row.view_code, k=k)
        for row, vector in zip(query, query_vectors, strict=True)
    }


def query_truths(query: tuple[ImageRecord, ...]) -> tuple[QueryTruth, ...]:
    return tuple(QueryTruth(row.image_key, row.vehicle_id, row.view_code) for row in query)


def evaluate_catalog(
    features: FloatArray,
    query: tuple[ImageRecord, ...],
    gallery: tuple[ImageRecord, ...],
    center: FitCenter,
    *,
    feature_id: str,
    method: str,
    protocol_id: str,
    output: Path | None,
    query_key: str | None,
    checkpoint: Path | None,
    center_inputs: bool,
    linear: bool,
    expected_step: int | None,
) -> dict[str, object]:
    if (output is None) == (query_key is None):
        raise CarTraceError("Evaluation needs exactly one output directory or catalog query key")
    transform: Callable[[FloatArray], FloatArray]
    if method == "C":
        if checkpoint is None:
            raise CarTraceError("Method C requires a projection checkpoint")
        model = load_projection(
            checkpoint,
            center,
            feature_id=feature_id,
            center_inputs=center_inputs,
            linear=linear,
            expected_step=expected_step,
        )
        with checkpoint.open("rb") as handle:
            checkpoint_id = hashlib.file_digest(handle, "sha256").hexdigest()
        space = EmbeddingSpace("C", f"{feature_id}:{center.identity}:C:{checkpoint_id}")

        def transform(raw: FloatArray) -> FloatArray:
            return project(model, raw, center, center_inputs=center_inputs)
    else:
        space = baseline_space(method, feature_id, center)
        transform = normalize_embeddings if method == "A" else center.transform
    gallery_id = catalog_sha256(gallery)
    if output is None:
        assert query_key is not None
        selected = tuple(row for row in query if row.image_key == query_key)
        if len(selected) != 1:
            raise CarTraceError(f"Query {query_key!r} is not in the selected query manifest")
        rankings = rank_catalog(features, selected, gallery, transform, space, k=5)
        return {
            "protocol_id": protocol_id,
            "method": method,
            "query_key": query_key,
            "gallery_id": gallery_id,
            "candidates": [asdict(row) for row in rankings[query_key]],
        }
    rankings = rank_catalog(features, query, gallery, transform, space)
    metadata = RunMetadata(output.name, protocol_id, gallery_id, method, space.transform_id)
    run = write_evaluation_run(output, metadata, query_truths(query), rankings)
    return {"protocol_id": protocol_id, "method": method, "metrics": asdict(run.metrics)}
