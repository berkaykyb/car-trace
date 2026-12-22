"""Check that a fixed group of fit images can be learned by the projection."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict, replace
from math import isclose, log

import torch

from nive.data import ImageRecord, catalog_sha256
from nive.errors import CarTraceError
from nive.retrieval import FloatArray
from nive.splits import make_development_split
from nive.training import PKSampler, TrainingConfig, train_projection, validate_training_cache
from nive.transforms import fit_center


def check_learning(
    features: FloatArray,
    records: tuple[ImageRecord, ...],
    config: TrainingConfig,
    *,
    feature_id: str,
    validation_ids: int = 140,
    split_seed: int = 42,
) -> dict[str, object]:
    """Repeat one group with two different views per vehicle and compare training losses."""
    if config.steps < 2 or config.frames != 2 or not feature_id.strip():
        raise CarTraceError(
            "Learning check needs at least two steps, two frames per vehicle, and a feature ID"
        )
    validate_training_cache(features, records)
    split = make_development_split(records, validation_ids=validation_ids, seed=split_seed)
    views: dict[int, set[str]] = defaultdict(set)
    for row in split.fit:
        views[row.vehicle_id].add(row.view_code)
    eligible_ids = {vehicle_id for vehicle_id, codes in views.items() if len(codes) >= 2}
    if len(eligible_ids) < config.identities:
        raise CarTraceError(
            f"Learning check needs {config.identities} fit vehicles with two views; "
            f"found {len(eligible_ids)}. Use fewer identities or review the training split."
        )
    eligible = tuple(row for row in split.fit if row.vehicle_id in eligible_ids)
    config = replace(config, avoid_repeat=True)
    batch = PKSampler(
        eligible,
        identities=config.identities,
        frames=config.frames,
        seed=config.seed,
        avoid_repeat=config.avoid_repeat,
    ).sample()
    group = tuple(eligible[index] for index in sorted(batch.indices.tolist()))
    center = fit_center(features, group)
    _, trace = train_projection(features, group, center, config)
    first_loss, last_loss = trace[0].loss, trace[-1].loss
    uniform_loss = log(len(group) - 1)
    if last_loss >= first_loss or isclose(first_loss, last_loss, rel_tol=1e-6, abs_tol=1e-8):
        raise CarTraceError(
            f"Learning check did not lower fixed-group loss ({first_loss:.8g} to {last_loss:.8g}). "
            "Review the fit features and optimizer settings."
        )
    if last_loss >= uniform_loss or isclose(last_loss, uniform_loss, rel_tol=1e-6, abs_tol=1e-8):
        raise CarTraceError(
            f"Learning check did not beat uniform matching loss ({last_loss:.8g} vs "
            f"{uniform_loss:.8g}). Review the fit features and optimizer settings."
        )
    return {
        "run_kind": "fit_learning_check",
        "feature_id": feature_id,
        "fit_split_sha256": catalog_sha256(split.fit),
        "group_sha256": center.fit_sha256,
        "center_id": center.identity,
        "split_seed": split_seed,
        "validation_ids": validation_ids,
        "rows": len(group),
        "config": asdict(config),
        "device": "cpu",
        "pytorch": str(torch.__version__),
        "first_loss": first_loss,
        "last_loss": last_loss,
        "uniform_loss": uniform_loss,
    }
