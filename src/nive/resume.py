"""Atomic local checkpoints for continuing an in-progress CPU training run."""

from __future__ import annotations

from contextlib import suppress
from dataclasses import asdict, dataclass
from math import isfinite
from pathlib import Path
from pickle import UnpicklingError
from tempfile import NamedTemporaryFile

import torch
from torch import Tensor

from nive.errors import CarTraceError
from nive.training import TrainingState, TrainingStep

_VERSION = 1
_MAX_BYTES = 32 * 1024 * 1024
ValidationRow = tuple[int, float, float, float]


@dataclass(frozen=True, slots=True)
class ResumeContext:
    feature_id: str
    query_sha256: str
    gallery_sha256: str
    validation_every: int


def save_training_state(
    path: Path,
    state: TrainingState,
    context: ResumeContext,
    validation: list[ValidationRow],
) -> None:
    """Replace only the last complete state in the current training run."""
    staged: Path | None = None
    try:
        with NamedTemporaryFile(dir=path.parent, suffix=".pt.partial", delete=False) as handle:
            staged = Path(handle.name)
            torch.save(
                {
                    "version": _VERSION,
                    "context": asdict(context),
                    "step": state.step,
                    "provenance": state.provenance,
                    "model": state.model,
                    "optimizer": state.optimizer,
                    "sampler_rng": state.sampler_rng,
                    "torch_rng": state.torch_rng,
                    "trace": [asdict(record) for record in state.trace],
                    "validation": validation,
                },
                handle,
            )
            if handle.tell() > _MAX_BYTES:
                raise CarTraceError("Training checkpoint exceeds the size limit")
        staged.replace(path)
    finally:
        if staged is not None:
            with suppress(FileNotFoundError):
                staged.unlink()


def load_training_state(
    path: Path, context: ResumeContext
) -> tuple[TrainingState, list[ValidationRow]]:
    try:
        if not 0 < path.stat().st_size <= _MAX_BYTES:
            raise CarTraceError("Training checkpoint has an invalid size")
        payload = torch.load(path, weights_only=True, map_location="cpu")
    except CarTraceError:
        raise
    except (OSError, EOFError, RuntimeError, ValueError, UnpicklingError) as exc:
        raise CarTraceError("Cannot read the training checkpoint") from exc
    if not isinstance(payload, dict) or payload.get("version") != _VERSION:
        raise CarTraceError("Unsupported training checkpoint schema")
    if payload.get("context") != asdict(context):
        raise CarTraceError("Checkpoint cache, validation manifest, or interval does not match")
    step = payload.get("step")
    raw_trace = payload.get("trace")
    raw_validation = payload.get("validation")
    torch_rng = payload.get("torch_rng")
    provenance, weights, optimizer, sampler = (
        payload.get("provenance"),
        payload.get("model"),
        payload.get("optimizer"),
        payload.get("sampler_rng"),
    )
    if (
        type(step) is not int
        or step < 1
        or not isinstance(raw_trace, list)
        or len(raw_trace) != step
        or not isinstance(raw_validation, list)
        or not isinstance(torch_rng, Tensor)
        or torch_rng.dtype != torch.uint8
        or torch_rng.ndim != 1
        or not isinstance(provenance, dict)
        or not isinstance(weights, dict)
        or not isinstance(optimizer, dict)
        or not isinstance(sampler, dict)
    ):
        raise CarTraceError("Invalid training checkpoint state")

    trace = []
    for expected_step, item in enumerate(raw_trace, 1):
        if (
            not isinstance(item, dict)
            or set(item) != {"step", "loss", "gradient_norm", "repeated_frames"}
            or type(item["step"]) is not int
            or item["step"] != expected_step
            or type(item["repeated_frames"]) is not int
            or item["repeated_frames"] < 0
            or not all(
                isinstance(item[key], int | float) and isfinite(item[key]) and item[key] >= 0
                for key in ("loss", "gradient_norm")
            )
        ):
            raise CarTraceError("Invalid checkpoint loss history")
        trace.append(TrainingStep(**item))
    validation: list[ValidationRow] = []
    previous = 0
    for item in raw_validation:
        if (
            not isinstance(item, tuple | list)
            or len(item) != 4
            or type(item[0]) is not int
            or not previous < item[0] <= step
            or not all(isinstance(value, int | float) and 0 <= value <= 1 for value in item[1:])
        ):
            raise CarTraceError("Invalid checkpoint validation history")
        validation.append((item[0], float(item[1]), float(item[2]), float(item[3])))
        previous = item[0]
    return TrainingState(
        provenance, weights, optimizer, sampler, torch_rng, tuple(trace)
    ), validation
