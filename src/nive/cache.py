"""Persist reusable raw OSNet feature matrices in deterministic row order."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Sequence
from contextlib import suppress
from dataclasses import asdict, dataclass
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any
from zipfile import BadZipFile, ZipFile

import numpy as np
from numpy.lib import format as npy_format
from numpy.typing import NDArray

from nive.data import CATALOG_ORDER, ImageRecord, Split, catalog_sha256
from nive.encoder import EMBEDDING_SIZE, OSNET_SHA384, PREPROCESS_ID, EncoderProfile, FloatArray
from nive.errors import CarTraceError

_SCHEMA = 1
_MAX_ARRAY_BYTES = 128 * 1024 * 1024
_MAX_MANIFEST_BYTES = 32 * 1024
_MEMBERS = frozenset({"X.npy", "names.npy", "manifest.npy"})


@dataclass(frozen=True, slots=True)
class FeatureCache:
    features: FloatArray
    names: tuple[str, ...]
    manifest: dict[str, object]


def select_partition(records: Sequence[ImageRecord], partition: str) -> tuple[ImageRecord, ...]:
    if partition == "train":
        selected = tuple(row for row in records if row.split is Split.TRAIN)
    elif partition == "test":
        selected = tuple(row for row in records if row.split is not Split.TRAIN)
    else:
        raise CarTraceError("Cache partition must be train or test")
    if not selected or any(record.row_index != index for index, record in enumerate(selected)):
        raise CarTraceError(f"Invalid {partition} feature row ordering")
    return selected


def assemble_features(
    records: Sequence[ImageRecord], encoded: Iterable[tuple[int, FloatArray]]
) -> FloatArray:
    """Accept bounded results in any completion order and write each row exactly once."""
    if not records or any(row.row_index != index for index, row in enumerate(records)):
        raise CarTraceError("Feature records must contain consecutive ordered row indices")
    matrix = np.empty((len(records), EMBEDDING_SIZE), dtype=np.float32)
    written = np.zeros(len(records), dtype=np.bool_)
    for index, vector in encoded:
        if not 0 <= index < len(records) or written[index]:
            raise CarTraceError(f"Unexpected or duplicate feature row: {index}")
        if vector.shape != (EMBEDDING_SIZE,) or vector.dtype != np.float32:
            raise CarTraceError(f"Invalid feature shape or dtype for {records[index].image_key!r}")
        matrix[index] = vector
        written[index] = True
    if not written.all():
        raise CarTraceError(f"Feature rows missing: {int((~written).sum())}")
    _validate_matrix(matrix, len(records))
    return matrix


def _validate_matrix(matrix: FloatArray, rows: int) -> None:
    if matrix.shape != (rows, EMBEDDING_SIZE) or matrix.dtype != np.float32:
        raise CarTraceError("Cached features must have shape (rows, 512) and dtype float32")
    if (
        not np.isfinite(matrix).all()
        or (np.linalg.norm(matrix.astype(np.float64), axis=1) < 1e-8).any()
    ):
        raise CarTraceError("Cached features contain a non-finite or near-zero row")


def _inputs(
    rows: tuple[ImageRecord, ...], archive_sha256: str, partition: str
) -> dict[str, object]:
    if select_partition(rows, partition) != rows:
        raise CarTraceError("Feature rows must belong to a single partition")
    return {
        "schema": _SCHEMA,
        "partition": partition,
        "archive_sha256": archive_sha256,
        "catalog_order": CATALOG_ORDER,
        "keys_sha256": catalog_sha256(rows),
        "shape": [len(rows), EMBEDDING_SIZE],
    }


def _matrix_digest(matrix: FloatArray) -> str:
    return hashlib.sha256(
        memoryview(np.ascontiguousarray(matrix, dtype="<f4")).cast("B")
    ).hexdigest()


def save_feature_cache(
    path: Path,
    matrix: FloatArray,
    rows: tuple[ImageRecord, ...],
    *,
    archive_sha256: str,
    partition: str,
    profile: EncoderProfile,
) -> FeatureCache:
    """Publish a complete NPZ by replacing a sibling staging file atomically."""
    metadata = _inputs(rows, archive_sha256, partition)
    _validate_matrix(matrix, len(rows))
    metadata["encoder"] = json.loads(json.dumps(asdict(profile)))
    _validate_profile(metadata["encoder"])
    metadata["features_sha256"] = _matrix_digest(matrix)
    names = tuple(row.image_key for row in rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = path.with_name(path.name + ".lock")
    try:
        with lock.open("x", encoding="utf-8"):
            pass
    except FileExistsError as exc:
        raise CarTraceError("A cache writer lock already exists") from exc

    staging: Path | None = None
    try:
        if path.exists():
            raise CarTraceError("Cache output already exists")
        with NamedTemporaryFile(dir=path.parent, suffix=".npz.partial", delete=False) as handle:
            staging = Path(handle.name)
            np.savez(
                handle,
                X=matrix,
                names=np.array(names, dtype=np.str_),
                manifest=np.str_(json.dumps(metadata, sort_keys=True)),
            )
        staging.replace(path)
    finally:
        if staging is not None:
            with suppress(FileNotFoundError):
                staging.unlink()
        lock.unlink()
    return FeatureCache(matrix, names, metadata)


def _validate_profile(raw: object) -> None:
    if (
        not isinstance(raw, dict)
        or raw.get("model_sha384") != OSNET_SHA384
        or raw.get("preprocess") != PREPROCESS_ID
        or raw.get("device") != "CPU"
        or raw.get("precision") != "f32"
        or not isinstance(raw.get("openvino"), str)
        or not raw["openvino"]
    ):
        raise CarTraceError("Cache does not use the expected OSNet CPU profile")


def _read_array(
    archive: ZipFile, name: str, shape: tuple[int, ...], *, text: bool = False, byte_limit: int
) -> NDArray[Any]:
    entry = archive.getinfo(name)
    if not 0 < entry.file_size <= byte_limit:
        raise CarTraceError(f"Invalid feature cache member size: {name}")
    with archive.open(entry) as handle:
        blob = handle.read(byte_limit + 1)
    with BytesIO(blob) as handle:
        version = npy_format.read_magic(handle)  # type: ignore[no-untyped-call]
        if version == (1, 0):
            declared_shape, _, dtype = npy_format.read_array_header_1_0(handle)  # type: ignore[no-untyped-call]
        elif version == (2, 0):
            declared_shape, _, dtype = npy_format.read_array_header_2_0(handle)  # type: ignore[no-untyped-call]
        else:
            raise CarTraceError(f"Unsupported NPY header version: {name}")
        if declared_shape != shape or (dtype.kind != "U" if text else dtype != np.float32):
            raise CarTraceError(f"Unexpected feature cache member type or shape: {name}")
        count = 1
        for size in shape:
            count *= size
        if count * dtype.itemsize != len(blob) - handle.tell():
            raise CarTraceError(f"Truncated or oversized cache array: {name}")
        handle.seek(0)
        result = np.load(handle, allow_pickle=False)
        if not isinstance(result, np.ndarray):
            raise CarTraceError(f"Expected an NPY array: {name}")
        return result


def read_feature_cache(
    path: Path,
    rows: tuple[ImageRecord, ...],
    *,
    archive_sha256: str,
    partition: str,
    expected_profile: EncoderProfile | None = None,
) -> FeatureCache:
    metadata = _inputs(rows, archive_sha256, partition)
    expected_names = tuple(row.image_key for row in rows)
    try:
        if path.stat().st_size > _MAX_ARRAY_BYTES:
            raise CarTraceError("Feature cache exceeds size limit")
        with ZipFile(path) as archive:
            members = archive.namelist()
            if len(members) != len(_MEMBERS) or set(members) != _MEMBERS:
                raise CarTraceError("Unexpected feature cache members")
            raw = _read_array(
                archive, "manifest.npy", (), text=True, byte_limit=_MAX_MANIFEST_BYTES
            )
            manifest = json.loads(raw.item())
            if not isinstance(manifest, dict) or any(
                manifest.get(key) != value for key, value in metadata.items()
            ):
                raise CarTraceError("Feature cache does not match archive, partition, or row order")
            _validate_profile(manifest.get("encoder"))
            if expected_profile is not None and manifest["encoder"] != json.loads(
                json.dumps(asdict(expected_profile))
            ):
                raise CarTraceError("Feature cache does not match the active inference profile")
            names = tuple(
                _read_array(
                    archive, "names.npy", (len(rows),), text=True, byte_limit=_MAX_ARRAY_BYTES
                ).tolist()
            )
            if names != expected_names:
                raise CarTraceError("Feature cache names do not match the ordered catalog")
            matrix = _read_array(
                archive, "X.npy", (len(rows), EMBEDDING_SIZE), byte_limit=_MAX_ARRAY_BYTES
            )
    except CarTraceError:
        raise
    except (BadZipFile, OSError, ValueError, EOFError, TypeError) as exc:
        raise CarTraceError("Cannot read feature cache") from exc
    _validate_matrix(matrix, len(rows))
    if _matrix_digest(matrix) != manifest.get("features_sha256"):
        raise CarTraceError("Feature matrix digest mismatch")
    return FeatureCache(matrix, names, manifest)
