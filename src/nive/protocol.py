"""Read the approved input binding for evaluation on the official test partition."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

import yaml  # type: ignore[import-untyped]

from nive.errors import CarTraceError

FINAL_PROTOCOL = "nive1303-final-cross-view-v1"
_DIGEST_FIELDS = (
    "archive_sha256",
    "train_features_sha256",
    "fit_sha256",
    "query_sha256",
    "gallery_sha256",
)


@dataclass(frozen=True, slots=True)
class TestProtocol:
    lock_sha256: str
    inputs: dict[str, str]
    projection_steps: int
    projection_linear: bool
    projection_center_inputs: bool

    @property
    def identity(self) -> str:
        return f"{FINAL_PROTOCOL}:{self.lock_sha256}"

    def verify_inputs(self, **observed: str) -> None:
        if observed.keys() != self.inputs.keys():
            raise CarTraceError("Final protocol verification requires all five input digests")
        for field, expected in self.inputs.items():
            if observed[field] != expected:
                raise CarTraceError(
                    f"Final protocol {field} mismatch: expected {expected}, got {observed[field]}. "
                    "Use the archive and cache referenced by the approved lock."
                )


def read_test_protocol(path: Path) -> TestProtocol:
    try:
        with path.open("rb") as handle:
            content = handle.read(64 * 1024 + 1)
        if len(content) > 64 * 1024:
            raise CarTraceError("Final protocol lock exceeds 64 KiB")
        document = yaml.safe_load(content.decode("utf-8"))
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        raise CarTraceError("Cannot read final protocol lock as UTF-8 YAML") from exc
    if (
        not isinstance(document, dict)
        or type(document.get("schema_version")) is not int
        or document["schema_version"] != 1
        or document.get("protocol_id") != FINAL_PROTOCOL
    ):
        raise CarTraceError(
            "Final protocol lock must declare schema version 1 and the final protocol"
        )
    inputs = document.get("evaluation")
    if not isinstance(inputs, dict) or inputs.keys() != set(_DIGEST_FIELDS):
        raise CarTraceError("Final protocol lock must contain the five evaluation input digests")
    for field in _DIGEST_FIELDS:
        value = inputs[field]
        if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
            raise CarTraceError(f"Final protocol {field} must be a lowercase SHA-256 digest")
    projection = document.get("projection")
    if not isinstance(projection, dict) or projection.keys() != {
        "steps",
        "linear",
        "center_inputs",
    }:
        raise CarTraceError("Final protocol lock must specify the projection steps and input mode")
    steps, linear, center_inputs = (projection[key] for key in ("steps", "linear", "center_inputs"))
    if (
        type(steps) is not int
        or steps < 1
        or type(linear) is not bool
        or type(center_inputs) is not bool
    ):
        raise CarTraceError("Final protocol projection needs positive steps and boolean modes")
    return TestProtocol(hashlib.sha256(content).hexdigest(), inputs, steps, linear, center_inputs)
