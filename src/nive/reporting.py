"""Persist and reproduce recorded retrieval evaluations."""

from __future__ import annotations

import csv
import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

from nive.errors import CarTraceError
from nive.evaluation import Evaluation, QueryRank, QueryTruth, rank_query, summarize_ranks
from nive.retrieval import Candidate

SCHEMA_VERSION = 1
_RANK_FIELDS = ("image_key", "vehicle_id", "view_code", "true_rank", "candidate_count")
_PREDICTION_FIELDS = (
    "query_key",
    "method",
    "rank",
    "vehicle_id",
    "image_key",
    "view_code",
    "similarity",
)
_DATA_FILES = ("ranks.csv", "predictions.csv")


@dataclass(frozen=True, slots=True)
class RunMetadata:
    run_id: str
    protocol_id: str
    gallery_id: str
    method: str
    transform_id: str

    def __post_init__(self) -> None:
        fields = (self.run_id, self.protocol_id, self.gallery_id, self.method, self.transform_id)
        if any(not value.strip() for value in fields):
            raise CarTraceError("Run, protocol, gallery, method, and transform IDs are required")


@dataclass(frozen=True, slots=True)
class RecordedRun:
    metadata: RunMetadata
    ranks: tuple[QueryRank, ...]
    metrics: Evaluation


def _file_sha256(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def _write_json(path: Path, value: object) -> None:
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")


def write_evaluation_run(
    directory: Path,
    metadata: RunMetadata,
    truths: Sequence[QueryTruth],
    rankings: Mapping[str, Sequence[Candidate]],
) -> RecordedRun:
    """Write a new run from complete rankings and publish its manifest last."""
    if directory.name != metadata.run_id:
        raise CarTraceError("Output directory name must match the run ID")
    keys = [truth.image_key for truth in truths]
    if len(set(keys)) != len(keys) or set(keys) != rankings.keys():
        raise CarTraceError("Rankings must match the unique expected query keys")
    rows = tuple(rank_query(truth, rankings[truth.image_key]) for truth in truths)
    metrics = summarize_ranks(rows, expected_keys=keys)

    directory.mkdir(parents=True, exist_ok=False)
    with (directory / "ranks.csv").open("x", newline="", encoding="utf-8") as handle:
        ranks_writer = csv.writer(handle)
        ranks_writer.writerow(_RANK_FIELDS)
        ranks_writer.writerows(
            (
                row.truth.image_key,
                row.truth.vehicle_id,
                row.truth.view_code,
                row.rank,
                row.candidate_count,
            )
            for row in rows
        )
    with (directory / "predictions.csv").open("x", newline="", encoding="utf-8") as handle:
        predictions_writer = csv.writer(handle)
        predictions_writer.writerow(_PREDICTION_FIELDS)
        predictions_writer.writerows(
            (
                query_key,
                metadata.method,
                result.rank,
                result.vehicle_id,
                result.image_key,
                result.view_code,
                result.similarity,
            )
            for query_key in keys
            for result in rankings[query_key][:5]
        )
    _write_json(directory / "metrics.json", asdict(metrics))
    pending = directory / "manifest.json.partial"
    _write_json(
        pending,
        {
            "schema_version": SCHEMA_VERSION,
            "run": asdict(metadata),
            "expected_query_keys": keys,
            "sha256": {name: _file_sha256(directory / name) for name in _DATA_FILES},
        },
    )
    pending.replace(directory / "manifest.json")
    return RecordedRun(metadata, rows, metrics)


def _read_ranks(path: Path) -> tuple[QueryRank, ...]:
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(_RANK_FIELDS):
            raise CarTraceError("Invalid ranks.csv header")
        ranks = []
        for line in reader:
            if None in line or None in line.values():
                raise CarTraceError(f"Incomplete ranks.csv row at line {reader.line_num}")
            try:
                truth = QueryTruth(line["image_key"], int(line["vehicle_id"]), line["view_code"])
                ranks.append(QueryRank(truth, int(line["true_rank"]), int(line["candidate_count"])))
            except ValueError as exc:
                raise CarTraceError(f"Invalid rank at ranks.csv line {reader.line_num}") from exc
        return tuple(ranks)


def read_evaluation_run(directory: Path, *, expected_protocol: str | None = None) -> RecordedRun:
    """Recompute metrics from validated ranks rather than reading cached metric values."""
    try:
        manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        if not isinstance(manifest, dict) or manifest.get("schema_version") != SCHEMA_VERSION:
            raise CarTraceError("Unsupported evaluation manifest schema")
        raw_metadata = manifest.get("run")
        if (
            not isinstance(raw_metadata, dict)
            or raw_metadata.keys() != RunMetadata.__dataclass_fields__.keys()
            or not all(isinstance(value, str) for value in raw_metadata.values())
        ):
            raise CarTraceError("Invalid evaluation run metadata")
        metadata = RunMetadata(**raw_metadata)
        if metadata.run_id != directory.name:
            raise CarTraceError("Run directory does not match the manifest run ID")
        if expected_protocol is not None and metadata.protocol_id != expected_protocol:
            raise CarTraceError("Run protocol does not match the requested protocol")
        keys = manifest.get("expected_query_keys")
        if not isinstance(keys, list) or not all(isinstance(key, str) and key for key in keys):
            raise CarTraceError("Invalid expected query manifest")
        digests = manifest.get("sha256")
        if not isinstance(digests, dict) or set(digests) != set(_DATA_FILES):
            raise CarTraceError("Invalid evaluation artifact digest manifest")
        for name in _DATA_FILES:
            if _file_sha256(directory / name) != digests[name]:
                raise CarTraceError(f"Run artifact digest mismatch: {name}")
        rows = _read_ranks(directory / "ranks.csv")
    except (OSError, UnicodeError, csv.Error, json.JSONDecodeError) as exc:
        raise CarTraceError("Cannot read the recorded evaluation run") from exc
    return RecordedRun(metadata, rows, summarize_ranks(rows, expected_keys=keys))


def validate_comparison(reference: RecordedRun, candidate: RecordedRun) -> None:
    if reference.metadata.protocol_id != candidate.metadata.protocol_id:
        raise CarTraceError("Paired runs use different protocols")
    if reference.metadata.gallery_id != candidate.metadata.gallery_id:
        raise CarTraceError("Paired runs use different gallery manifests")
