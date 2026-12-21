"""Sample within the fit split and optimize the small CPU projection."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from math import isfinite
from typing import cast

import numpy as np
import torch
from numpy.typing import NDArray
from torch import Tensor

from nive.data import VIEW_CODES, ImageRecord, Split, catalog_sha256
from nive.errors import CarTraceError
from nive.model import INPUT_FEATURES, ProjectionHead, supervised_contrastive_loss
from nive.retrieval import FloatArray, normalize_embeddings
from nive.transforms import FitCenter, select_rows


@dataclass(frozen=True, slots=True)
class Batch:
    indices: NDArray[np.int64]
    labels: NDArray[np.int64]
    repeated_frames: int


class PKSampler:
    """Select P identities without replacement and K frames per identity."""

    def __init__(
        self,
        fit: Sequence[ImageRecord],
        *,
        identities: int = 64,
        frames: int = 4,
        seed: int = 42,
        avoid_repeat: bool = False,
    ) -> None:
        by_identity: dict[int, dict[str, list[int]]] = defaultdict(lambda: defaultdict(list))
        for index, row in enumerate(fit):
            if row.split is not Split.TRAIN or row.view_code not in VIEW_CODES:
                raise CarTraceError("Sampler needs fit training rows with known view codes")
            by_identity[row.vehicle_id][row.view_code].append(index)
        if not 2 <= identities <= len(by_identity) or frames < 2 or seed < 0:
            raise CarTraceError("Batch needs at least two available identities and frames per ID")
        self._groups = by_identity
        self._identities = tuple(sorted(by_identity))
        self._rng = np.random.default_rng(seed)
        self._p = identities
        self._k = frames
        self._avoid_repeat = avoid_repeat

    def sample(self) -> Batch:
        indices: list[int] = []
        labels: list[int] = []
        for chosen in self._rng.choice(self._identities, self._p, replace=False):
            identity = int(chosen)
            pools = self._groups[identity]
            view_order = [str(view) for view in self._rng.permutation(sorted(pools))]
            unique_pools: dict[str, list[int]] = {}
            for frame_number in range(self._k):
                view = view_order[frame_number % len(view_order)]
                if self._avoid_repeat and view not in unique_pools:
                    unique_pools[view] = self._rng.permutation(pools[view]).tolist()
                available = unique_pools.get(view)
                index = available.pop() if available else int(self._rng.choice(pools[view]))
                indices.append(index)
                labels.append(identity)
        return Batch(
            np.array(indices, dtype=np.int64),
            np.array(labels, dtype=np.int64),
            len(indices) - len(set(indices)),
        )


@dataclass(frozen=True, slots=True)
class TrainingConfig:
    steps: int = 300
    identities: int = 64
    frames: int = 4
    seed: int = 42
    learning_rate: float = 0.001
    weight_decay: float = 0.001
    temperature: float = 0.07
    threads: int = 2
    linear: bool = False
    center_inputs: bool = True
    avoid_repeat: bool = False

    def __post_init__(self) -> None:
        if (
            self.steps < 1
            or self.identities < 2
            or self.frames < 2
            or self.seed < 0
            or self.threads < 1
        ):
            raise CarTraceError("Invalid step, batch, seed, or CPU thread setting")
        if (
            not all(isfinite(x) for x in (self.learning_rate, self.weight_decay, self.temperature))
            or self.learning_rate <= 0
            or self.temperature <= 0
            or self.weight_decay < 0
        ):
            raise CarTraceError("Invalid optimizer learning rate, weight decay, or temperature")


@dataclass(frozen=True, slots=True)
class TrainingStep:
    step: int
    loss: float
    gradient_norm: float
    repeated_frames: int


def project(
    model: ProjectionHead, raw: FloatArray, center: FitCenter, *, center_inputs: bool = True
) -> FloatArray:
    inputs = center.transform(raw) if center_inputs else normalize_embeddings(raw)
    if inputs.ndim != 2 or inputs.shape[1] != INPUT_FEATURES:
        raise CarTraceError("Projection expects an FP32 matrix of 512-value features")
    was_training = model.training
    model.eval()
    try:
        with torch.inference_mode():
            embedded = cast(Tensor, model(torch.from_numpy(inputs))).numpy()
        return normalize_embeddings(embedded)
    finally:
        model.train(was_training)


def train_projection(
    raw_features: FloatArray,
    fit: tuple[ImageRecord, ...],
    center: FitCenter,
    config: TrainingConfig,
    *,
    on_step: Callable[[TrainingStep, ProjectionHead], None] | None = None,
) -> tuple[ProjectionHead, tuple[TrainingStep, ...]]:
    """Train on fit rows only and preserve the caller's RNG and CPU thread setting."""
    if catalog_sha256(fit) != center.fit_sha256:
        raise CarTraceError("Projection training center does not belong to the requested fit split")
    raw_fit = select_rows(raw_features, fit)
    inputs = center.transform(raw_fit) if config.center_inputs else normalize_embeddings(raw_fit)
    if inputs.shape[1] != INPUT_FEATURES:
        raise CarTraceError("Projection requires 512 raw OSNet features")
    fit_tensor = torch.from_numpy(inputs)
    sampler = PKSampler(
        fit,
        identities=config.identities,
        frames=config.frames,
        seed=config.seed,
        avoid_repeat=config.avoid_repeat,
    )

    previous_threads = torch.get_num_threads()
    previous_deterministic = torch.are_deterministic_algorithms_enabled()
    previous_warn_only = torch.is_deterministic_algorithms_warn_only_enabled()
    torch.set_num_threads(config.threads)
    torch.use_deterministic_algorithms(True)
    trace: list[TrainingStep] = []
    try:
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(config.seed)
            model = ProjectionHead(linear=config.linear)
            optimizer = torch.optim.AdamW(
                model.parameters(), lr=config.learning_rate, weight_decay=config.weight_decay
            )
            for step in range(1, config.steps + 1):
                batch = sampler.sample()
                optimizer.zero_grad(set_to_none=True)
                projected = cast(Tensor, model(fit_tensor[torch.from_numpy(batch.indices)]))
                loss = supervised_contrastive_loss(
                    projected, torch.from_numpy(batch.labels), config.temperature
                )
                if not bool(torch.isfinite(loss).item()):
                    raise CarTraceError(f"Non-finite training loss at step {step}")
                torch.autograd.backward(loss)
                try:
                    gradient_norm = torch.nn.utils.get_total_norm(
                        [
                            parameter.grad
                            for parameter in model.parameters()
                            if parameter.grad is not None
                        ],
                        error_if_nonfinite=True,
                    )
                except RuntimeError as exc:
                    raise CarTraceError(f"Non-finite gradient at step {step}") from exc
                optimizer.step()
                record = TrainingStep(
                    step, float(loss.item()), float(gradient_norm.item()), batch.repeated_frames
                )
                trace.append(record)
                if on_step is not None:
                    on_step(record, model)
    finally:
        torch.use_deterministic_algorithms(previous_deterministic, warn_only=previous_warn_only)
        torch.set_num_threads(previous_threads)
    model.eval()
    return model, tuple(trace)
