"""References A and B and the fit-only mean applied before model C."""

from __future__ import annotations

import hashlib
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from nive.data import ImageRecord, Split, catalog_sha256
from nive.errors import CarTraceError
from nive.retrieval import EmbeddingSpace, FloatArray, normalize_embeddings


def select_rows(features: FloatArray, rows: Sequence[ImageRecord]) -> FloatArray:
    if features.ndim != 2 or not rows:
        raise CarTraceError("A feature matrix and at least one selected row are required")
    indices = [row.row_index for row in rows]
    if len(indices) != len(set(indices)) or any(
        not 0 <= index < len(features) for index in indices
    ):
        raise CarTraceError("Feature row selection contains duplicate or out-of-range indices")
    return features[indices]


@dataclass(frozen=True, slots=True)
class FitCenter:
    mean: FloatArray
    fit_sha256: str

    @property
    def identity(self) -> str:
        digest = hashlib.sha256(self.fit_sha256.encode("ascii"))
        digest.update(self.mean.astype("<f4", copy=False).tobytes())
        return digest.hexdigest()

    def transform(self, raw: FloatArray) -> FloatArray:
        if raw.ndim not in (1, 2) or raw.shape[-1] != self.mean.shape[0]:
            raise CarTraceError("Center and embeddings have different dimensions")
        return normalize_embeddings(normalize_embeddings(raw) - self.mean, minimum_norm=1e-12)


def fit_center(features: FloatArray, fit: tuple[ImageRecord, ...]) -> FitCenter:
    """Compute an image-weighted mean of normalized fit features."""
    if any(record.split is not Split.TRAIN for record in fit):
        raise CarTraceError("The feature mean must use only fit training images")
    unit_rows = normalize_embeddings(select_rows(features, fit))
    mean = unit_rows.mean(axis=0, dtype=np.float64).astype(np.float32)
    mean.flags.writeable = False
    return FitCenter(mean, catalog_sha256(fit))


def baseline_space(method: str, feature_id: str, center: FitCenter) -> EmbeddingSpace:
    if method == "A":
        return EmbeddingSpace(method, f"{feature_id}:l2-v1")
    if method == "B":
        return EmbeddingSpace(method, f"{feature_id}:center-v1:{center.identity}")
    raise CarTraceError(f"Unknown baseline method: {method!r}")
