"""Save and restore the learned projection for inference."""

from __future__ import annotations

from pathlib import Path
from pickle import UnpicklingError

import torch
from torch import Tensor

from nive.errors import CarTraceError
from nive.model import ProjectionHead
from nive.transforms import FitCenter


def save_projection(
    path: Path,
    model: ProjectionHead,
    center: FitCenter,
    *,
    feature_id: str,
    center_inputs: bool,
    step: int,
) -> None:
    if not feature_id.strip() or step < 1:
        raise CarTraceError("A checkpoint needs a feature identity and positive training step")
    with path.open("xb") as handle:
        torch.save(
            {
                "state_dict": model.state_dict(),
                "mean": torch.from_numpy(center.mean.copy()),
                "architecture": model.architecture,
                "feature_id": feature_id,
                "fit_sha256": center.fit_sha256,
                "center_inputs": center_inputs,
                "step": step,
            },
            handle,
        )


def load_projection(
    path: Path,
    center: FitCenter,
    *,
    feature_id: str,
    center_inputs: bool,
    linear: bool = False,
) -> ProjectionHead:
    """Load the local tensor checkpoint and require matching fit and input metadata."""
    try:
        checkpoint = torch.load(path, weights_only=True, map_location="cpu")
    except (OSError, EOFError, RuntimeError, ValueError, UnpicklingError) as exc:
        raise CarTraceError("Cannot load the projection checkpoint") from exc
    with torch.random.fork_rng(devices=[]):
        model = ProjectionHead(linear=linear)
    expected = {
        "architecture": model.architecture,
        "feature_id": feature_id,
        "fit_sha256": center.fit_sha256,
        "center_inputs": center_inputs,
    }
    if not isinstance(checkpoint, dict) or any(
        checkpoint.get(key) != value for key, value in expected.items()
    ):
        raise CarTraceError("Checkpoint model, fit, or feature metadata does not match")
    step = checkpoint.get("step")
    mean = checkpoint.get("mean")
    if (
        type(step) is not int
        or step < 1
        or not isinstance(mean, Tensor)
        or mean.layout != torch.strided
        or mean.dtype != torch.float32
        or not torch.equal(mean, torch.from_numpy(center.mean.copy()))
    ):
        raise CarTraceError("Invalid training step or fit mean in checkpoint")
    reference = model.state_dict()
    weights = checkpoint.get("state_dict")
    if not isinstance(weights, dict) or weights.keys() != reference.keys():
        raise CarTraceError("Invalid projection state dictionary")
    for key, expected_weight in reference.items():
        weight = weights[key]
        if (
            not isinstance(weight, Tensor)
            or weight.layout != torch.strided
            or weight.shape != expected_weight.shape
            or weight.dtype != expected_weight.dtype
            or not bool(torch.isfinite(weight).all().item())
        ):
            raise CarTraceError(f"Invalid projection tensor: {key}")
    model.load_state_dict(weights, strict=True)
    model.eval()
    return model
