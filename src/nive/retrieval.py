"""Exact cosine search, with one representative per eligible vehicle."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray

from nive.data import VIEW_CODES, ImageRecord, Split
from nive.errors import CarTraceError

FloatArray = NDArray[np.float32]
IntArray = NDArray[np.int64]
_UNIT_TOLERANCE = 1e-5


@dataclass(frozen=True, slots=True)
class EmbeddingSpace:
    method: str
    transform_id: str

    def __post_init__(self) -> None:
        if not self.method.strip() or not self.transform_id.strip():
            raise CarTraceError("Embedding method and transform identity are required")


@dataclass(frozen=True, slots=True)
class QueryVector:
    values: FloatArray
    space: EmbeddingSpace


@dataclass(frozen=True, slots=True)
class Candidate:
    rank: int
    vehicle_id: int
    image_key: str
    view_code: str
    similarity: float


@dataclass(frozen=True, slots=True)
class GalleryIndex:
    vectors: FloatArray
    records: tuple[ImageRecord, ...]
    space: EmbeddingSpace
    _ids: IntArray = field(init=False, repr=False)
    _eligible: dict[str | None, IntArray] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if self.vectors.ndim != 2 or self.vectors.shape[0] != len(self.records):
            raise CarTraceError("Gallery vectors must have one matrix row per record")
        if self.vectors.shape[1] == 0:
            raise CarTraceError("Gallery embedding dimension must be positive")
        if any(
            record.split is not Split.GALLERY
            or record.view_code not in VIEW_CODES
            or not 0 <= record.vehicle_id <= np.iinfo(np.int64).max
            for record in self.records
        ):
            raise CarTraceError("Gallery records must have valid identities and gallery view codes")
        if len({record.image_key for record in self.records}) != len(self.records):
            raise CarTraceError("Gallery image keys must be distinct")

        _check_unit(self.vectors, "Gallery")
        matrix = np.ascontiguousarray(self.vectors).copy()
        matrix.flags.writeable = False
        object.__setattr__(self, "vectors", matrix)
        ids = np.array([record.vehicle_id for record in self.records], dtype=np.int64)
        object.__setattr__(self, "_ids", ids)
        views = np.array([record.view_code for record in self.records], dtype=np.str_)
        eligible: dict[str | None, IntArray] = {None: np.arange(len(ids), dtype=np.int64)}
        eligible.update({code: np.flatnonzero(views != code) for code in VIEW_CODES})
        object.__setattr__(self, "_eligible", eligible)


def normalize_embeddings(vectors: FloatArray, *, minimum_norm: float = 1e-8) -> FloatArray:
    """Normalize a single feature or a matrix without changing its record order."""
    if vectors.ndim not in (1, 2) or vectors.shape[-1] == 0:
        raise CarTraceError("Expected a vector or a matrix of feature rows")
    if not np.isfinite(minimum_norm) or minimum_norm <= 0:
        raise CarTraceError("Minimum embedding norm must be finite and positive")
    if vectors.dtype != np.float32 or not np.isfinite(vectors).all():
        raise CarTraceError("Features must contain finite FP32 values")
    norms = np.linalg.norm(vectors.astype(np.float64), axis=-1, keepdims=True)
    if (norms < minimum_norm).any():
        raise CarTraceError("Cannot normalize a near-zero embedding")
    return np.asarray(vectors / norms, dtype=np.float32)


def _check_unit(vectors: FloatArray, label: str) -> None:
    if vectors.dtype != np.float32 or not np.isfinite(vectors).all():
        raise CarTraceError(f"{label} embeddings must contain finite FP32 values")
    norms = np.linalg.norm(vectors.astype(np.float64), axis=-1)
    if not np.allclose(norms, 1.0, atol=_UNIT_TOLERANCE, rtol=0.0):
        raise CarTraceError(f"{label} embeddings must be L2 normalized")


def search(
    query_vector: QueryVector,
    gallery_index: GalleryIndex,
    view_code: str | None,
    k: int | None = 5,
    *,
    external: bool = False,
) -> tuple[Candidate, ...]:
    """Search with query pixels and view only. Use k=None for the full identity rank."""
    if k is not None and k <= 0:
        raise CarTraceError("Number of candidates must be positive")
    if query_vector.space != gallery_index.space:
        raise CarTraceError("Query and gallery embedding spaces differ")
    if query_vector.values.shape != (gallery_index.vectors.shape[1],):
        raise CarTraceError("Query embedding dimension differs from the gallery")
    if view_code is None and not external:
        raise CarTraceError("A dataset query must have a view code")
    if view_code is not None and view_code not in VIEW_CODES:
        raise CarTraceError(f"Unknown query view code: {view_code!r}")
    _check_unit(query_vector.values, "Query")

    eligible = gallery_index._eligible[view_code]
    scores = gallery_index.vectors @ query_vector.values
    ids = gallery_index._ids
    sorted_rows = eligible[np.lexsort((eligible, ids[eligible], -scores[eligible]))]
    _, first_indices = np.unique(ids[sorted_rows], return_index=True)
    best_rows = sorted_rows[np.sort(first_indices)]
    return tuple(
        Candidate(
            rank,
            int(ids[row]),
            gallery_index.records[row].image_key,
            gallery_index.records[row].view_code,
            float(scores[row]),
        )
        for rank, row in enumerate(best_rows[:k], 1)
    )
