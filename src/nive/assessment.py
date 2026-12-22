"""Rank catalog queries through the same A/B/C path used in development."""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import asdict, dataclass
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


@dataclass(frozen=True, slots=True)
class PreparedCatalog:
    queries: tuple[ImageRecord, ...]
    vectors: FloatArray
    index: GalleryIndex

    def rank(self, position: int, *, k: int | None = None) -> tuple[Candidate, ...]:
        row = self.queries[position]
        return search(
            QueryVector(self.vectors[position], self.index.space), self.index, row.view_code, k=k
        )


def prepare_catalog(
    features: FloatArray,
    query: tuple[ImageRecord, ...],
    gallery: tuple[ImageRecord, ...],
    transform: Callable[[FloatArray], FloatArray],
    space: EmbeddingSpace,
) -> PreparedCatalog:
    index = GalleryIndex(transform(select_rows(features, gallery)), gallery, space)
    query_vectors = transform(select_rows(features, query))
    if query_vectors.shape != (len(query), index.vectors.shape[1]):
        raise CarTraceError("Expected one matching embedding per catalog query")
    query_vectors.flags.writeable = False
    return PreparedCatalog(query, query_vectors, index)


def rank_catalog(
    features: FloatArray,
    query: tuple[ImageRecord, ...],
    gallery: tuple[ImageRecord, ...],
    transform: Callable[[FloatArray], FloatArray],
    space: EmbeddingSpace,
    *,
    k: int | None = None,
) -> dict[str, tuple[Candidate, ...]]:
    catalog = prepare_catalog(features, query, gallery, transform, space)
    return {row.image_key: catalog.rank(position, k=k) for position, row in enumerate(query)}


def query_truths(query: tuple[ImageRecord, ...]) -> tuple[QueryTruth, ...]:
    return tuple(QueryTruth(row.image_key, row.vehicle_id, row.view_code) for row in query)


def load_method(
    center: FitCenter,
    *,
    feature_id: str,
    method: str,
    checkpoint: Path | None = None,
    center_inputs: bool = True,
    linear: bool = False,
    expected_step: int | None = None,
    seed: int | None = None,
) -> tuple[Callable[[FloatArray], FloatArray], EmbeddingSpace]:
    if method != "C":
        space = baseline_space(method, feature_id, center)
        return (normalize_embeddings if method == "A" else center.transform), space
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
    run_identity = f"{feature_id}:{center.identity}:C"
    if seed is not None:
        run_identity += f":seed={seed}"

    def transform(raw: FloatArray) -> FloatArray:
        return project(model, raw, center, center_inputs=center_inputs)

    return transform, EmbeddingSpace("C", f"{run_identity}:{checkpoint_id}")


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
    transform, space = load_method(
        center,
        feature_id=feature_id,
        method=method,
        checkpoint=checkpoint,
        center_inputs=center_inputs,
        linear=linear,
        expected_step=expected_step,
    )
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
