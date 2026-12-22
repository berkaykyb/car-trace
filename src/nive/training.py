"""Sample within the fit split and optimize the small CPU projection."""

from __future__ import annotations

import hashlib
import platform
from collections import defaultdict
from collections.abc import Callable, Sequence
from copy import deepcopy
from dataclasses import asdict, dataclass
from math import isfinite
from typing import cast

import numpy as np
import torch
from numpy.typing import NDArray
from torch import Tensor

from nive.data import VIEW_CODES, ImageRecord, Split, catalog_sha256
from nive.errors import CarTraceError
from nive.model import (
    INPUT_FEATURES,
    ProjectionHead,
    restore_projection_weights,
    supervised_contrastive_loss,
)
from nive.retrieval import FloatArray, normalize_embeddings
from nive.transforms import FitCenter, fit_center, select_rows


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

    def rng_state(self) -> dict[str, object]:
        return deepcopy(dict(self._rng.bit_generator.state))

    def restore_rng(self, state: dict[str, object]) -> None:
        try:
            self._rng.bit_generator.state = deepcopy(state)
        except (KeyError, ValueError, TypeError, OverflowError) as exc:
            raise CarTraceError("Invalid training sampler RNG state") from exc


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


@dataclass(frozen=True, slots=True)
class TrainingState:
    provenance: dict[str, object]
    model: dict[str, Tensor]
    optimizer: dict[str, object]
    sampler_rng: dict[str, object]
    torch_rng: Tensor
    trace: tuple[TrainingStep, ...]

    @property
    def step(self) -> int:
        return len(self.trace)


def _provenance(config: TrainingConfig, fit: FloatArray, center: FitCenter) -> dict[str, object]:
    recipe = asdict(config)
    recipe.pop("steps")
    feature_bytes = np.ascontiguousarray(fit, dtype="<f4")
    return {
        "recipe": recipe,
        "center_id": center.identity,
        "fit_sha256": center.fit_sha256,
        "fit_features_sha256": hashlib.sha256(memoryview(feature_bytes).cast("B")).hexdigest(),
        "numpy": np.__version__,
        "pytorch": str(torch.__version__),
        "host_system": platform.system(),
        "architecture": platform.machine(),
    }


def _restore_state(
    state: TrainingState,
    provenance: dict[str, object],
    model: ProjectionHead,
    optimizer: torch.optim.AdamW,
    sampler: PKSampler,
    config: TrainingConfig,
) -> None:
    if state.provenance != provenance:
        raise CarTraceError("Training state does not match the fit features, recipe, or runtime")
    if not 1 <= state.step <= config.steps or any(
        row.step != index
        or not isfinite(row.loss)
        or not isfinite(row.gradient_norm)
        or row.repeated_frames < 0
        for index, row in enumerate(state.trace, 1)
    ):
        raise CarTraceError("Training state has invalid step history or exceeds the requested step")
    restore_projection_weights(model, state.model)
    sampler.restore_rng(state.sampler_rng)
    initial_groups = [
        {key: value for key, value in group.items() if key != "params"}
        for group in optimizer.param_groups
    ]
    try:
        optimizer.load_state_dict(state.optimizer)
        torch.random.set_rng_state(state.torch_rng)
    except (ValueError, KeyError, RuntimeError, TypeError) as exc:
        raise CarTraceError("Cannot restore AdamW or PyTorch RNG state") from exc
    loaded_groups = [
        {key: value for key, value in group.items() if key != "params"}
        for group in optimizer.param_groups
    ]
    if loaded_groups != initial_groups:
        raise CarTraceError("AdamW parameter groups do not match the training recipe")
    if state.step:
        for parameter in model.parameters():
            parameter_state = optimizer.state.get(parameter)
            if not isinstance(parameter_state, dict) or set(parameter_state) != {
                "step",
                "exp_avg",
                "exp_avg_sq",
            }:
                raise CarTraceError("Checkpoint is missing an AdamW parameter state")
            for key in ("exp_avg", "exp_avg_sq"):
                value = parameter_state[key]
                if (
                    not isinstance(value, Tensor)
                    or value.shape != parameter.shape
                    or value.dtype != parameter.dtype
                    or not bool(value.isfinite().all().item())
                ):
                    raise CarTraceError(f"Invalid AdamW moment: {key}")
            adam_step = parameter_state["step"]
            if (
                not isinstance(adam_step, Tensor)
                or adam_step.shape != ()
                or adam_step.item() != state.step
            ):
                raise CarTraceError("AdamW update counter differs from the checkpoint step")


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


def validate_training_cache(features: FloatArray, records: tuple[ImageRecord, ...]) -> None:
    if features.ndim != 2 or len(features) != len(records):
        raise CarTraceError("Training cache must contain one matrix row per training record")
    if any(record.row_index != index for index, record in enumerate(records)):
        raise CarTraceError("Training cache must match the ordered training catalog")


def train_full_projection(
    features: FloatArray, records: tuple[ImageRecord, ...], config: TrainingConfig
) -> tuple[ProjectionHead, FitCenter, tuple[TrainingStep, ...]]:
    """Fit a fresh projection to an ordered official training cache without validation."""
    validate_training_cache(features, records)
    if len({row.image_key for row in records}) != len(records):
        raise CarTraceError("Full training image keys must be unique")
    center = fit_center(features, records)
    model, trace = train_projection(features, records, center, config)
    return model, center, trace


def train_projection(
    raw_features: FloatArray,
    fit: tuple[ImageRecord, ...],
    center: FitCenter,
    config: TrainingConfig,
    *,
    on_step: Callable[[TrainingStep, ProjectionHead], None] | None = None,
    resume: TrainingState | None = None,
    checkpoint_every: int = 30,
    on_checkpoint: Callable[[TrainingState], None] | None = None,
) -> tuple[ProjectionHead, tuple[TrainingStep, ...]]:
    """Train on fit rows only and preserve the caller's RNG and CPU thread setting."""
    if checkpoint_every < 1:
        raise CarTraceError("Checkpoint interval must be positive")
    if catalog_sha256(fit) != center.fit_sha256:
        raise CarTraceError("Projection training center does not belong to the requested fit split")
    raw_fit = select_rows(raw_features, fit)
    inputs = center.transform(raw_fit) if config.center_inputs else normalize_embeddings(raw_fit)
    if inputs.shape[1] != INPUT_FEATURES:
        raise CarTraceError("Projection requires 512 raw OSNet features")
    fit_tensor = torch.from_numpy(inputs)
    provenance = _provenance(config, raw_fit, center)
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
            if resume is not None:
                _restore_state(resume, provenance, model, optimizer, sampler, config)
                trace.extend(resume.trace)
            for step in range(len(trace) + 1, config.steps + 1):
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
                if on_checkpoint is not None and (
                    step % checkpoint_every == 0 or step == config.steps
                ):
                    on_checkpoint(
                        TrainingState(
                            deepcopy(provenance),
                            deepcopy(model.state_dict()),
                            deepcopy(optimizer.state_dict()),
                            sampler.rng_state(),
                            torch.random.get_rng_state(),
                            tuple(trace),
                        )
                    )
    finally:
        torch.use_deterministic_algorithms(previous_deterministic, warn_only=previous_warn_only)
        torch.set_num_threads(previous_threads)
    model.eval()
    return model, tuple(trace)
