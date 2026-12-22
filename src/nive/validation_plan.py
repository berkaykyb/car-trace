"""Freeze and verify the inputs and run identities of a validation grid."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from dataclasses import asdict
from pathlib import Path

import torch
import yaml  # type: ignore[import-untyped]

from nive.cache import FeatureCache
from nive.data import ImageRecord
from nive.errors import CarTraceError
from nive.splits import DEVELOPMENT_PROTOCOL, make_development_split
from nive.training import TrainingConfig

_GRID_KEYS = {
    "schema_version",
    "validation_ids",
    "split_seed",
    "validation_every",
    "checkpoint_every",
    "training",
    "seeds",
    "cells",
}
_TRAINING_KEYS = {"steps", "identities", "frames", "threads", "weight_decay"}


def _source() -> dict[str, str]:
    try:
        root = Path(
            subprocess.check_output(
                ["git", "rev-parse", "--show-toplevel"], text=True, stderr=subprocess.PIPE
            ).strip()
        )
        locked_sources = ["src/nive", "pyproject.toml", "uv.lock"]
        git = ["git", "-C", str(root)]
        dirty = subprocess.check_output(
            [*git, "status", "--porcelain", "--untracked-files=all", "--", *locked_sources],
            text=True,
            stderr=subprocess.PIPE,
        )
        if dirty:
            raise CarTraceError(
                "Validation planning needs committed Python sources and dependencies"
            )
        commit = subprocess.check_output(
            [*git, "rev-parse", "HEAD"], text=True, stderr=subprocess.PIPE
        ).strip()
        with (root / "uv.lock").open("rb") as handle:
            lock_id = hashlib.file_digest(handle, "sha256").hexdigest()
    except (OSError, subprocess.SubprocessError) as exc:
        raise CarTraceError("Cannot identify the validation source commit and uv.lock") from exc
    return {"commit": commit, "lock_sha256": lock_id}


def _read_grid(path: Path) -> tuple[dict[str, int], dict[str, TrainingConfig], str]:
    try:
        content = path.read_bytes()
        grid = yaml.safe_load(content.decode("utf-8"))
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        raise CarTraceError("Cannot read validation grid as UTF-8 YAML") from exc
    if not isinstance(grid, dict) or grid.keys() != _GRID_KEYS:
        raise CarTraceError("Invalid validation grid fields")
    if type(grid["schema_version"]) is not int or grid["schema_version"] != 1:
        raise CarTraceError("Unsupported validation grid schema")
    settings = {
        key: grid[key]
        for key in ("validation_ids", "split_seed", "validation_every", "checkpoint_every")
    }
    if any(
        type(value) is not int or value < (0 if key == "split_seed" else 1)
        for key, value in settings.items()
    ):
        raise CarTraceError("Validation split and intervals need valid integer settings")
    common, seeds, cells = grid["training"], grid["seeds"], grid["cells"]
    if not isinstance(common, dict) or common.keys() != _TRAINING_KEYS:
        raise CarTraceError("Invalid common validation training settings")
    for key, value in common.items():
        expected_types = (int, float) if key == "weight_decay" else (int,)
        if type(value) not in expected_types:
            raise CarTraceError(f"Invalid grid training value for {key}")
    if (
        not isinstance(seeds, list)
        or not seeds
        or any(type(seed) is not int or seed < 0 for seed in seeds)
        or len(seeds) != len(set(seeds))
    ):
        raise CarTraceError("Validation grid needs unique non-negative training seeds")
    if not isinstance(cells, list) or not cells:
        raise CarTraceError("Validation grid needs at least one cell")
    runs: dict[str, TrainingConfig] = {}
    seen: set[tuple[float, float]] = set()
    for index, cell in enumerate(cells, 1):
        if (
            not isinstance(cell, dict)
            or cell.keys() != {"learning_rate", "temperature"}
            or any(type(value) not in (int, float) for value in cell.values())
        ):
            raise CarTraceError(
                "Each validation cell needs a numeric learning rate and temperature"
            )
        pair = (cell["learning_rate"], cell["temperature"])
        if pair in seen:
            raise CarTraceError("Validation grid cells must have unique settings")
        seen.add(pair)
        for seed in seeds:
            config = TrainingConfig(**common, **cell, seed=seed)
            runs[f"grid-{index:02d}-seed-{seed}"] = config
    return settings, runs, hashlib.sha256(content).hexdigest()


def build_validation_plan(
    grid_path: Path,
    archive_id: str,
    records: tuple[ImageRecord, ...],
    cache: FeatureCache,
) -> dict[str, object]:
    settings, runs, grid_id = _read_grid(grid_path)
    split = make_development_split(
        records, validation_ids=settings["validation_ids"], seed=settings["split_seed"]
    )
    fit_ids = len({row.vehicle_id for row in split.fit})
    if any(config.identities > fit_ids for config in runs.values()):
        raise CarTraceError("Validation grid needs more fit identities than the split contains")
    return {
        "schema_version": 1,
        "protocol_id": DEVELOPMENT_PROTOCOL,
        "grid_sha256": grid_id,
        "source": _source(),
        "archive_sha256": archive_id,
        "features_sha256": cache.manifest["features_sha256"],
        "encoder": cache.manifest["encoder"],
        "split": split.manifest(),
        "settings": settings,
        "device": "cpu",
        "pytorch": str(torch.__version__),
        "runs": {run_id: asdict(config) for run_id, config in runs.items()},
    }


def verify_validation_plan(plan_path: Path, observed: dict[str, object]) -> str:
    try:
        content = plan_path.read_bytes()
        planned = json.loads(content)
    except (OSError, ValueError) as exc:
        raise CarTraceError("Cannot read the validation plan as JSON") from exc
    if not isinstance(planned, dict) or planned.keys() != observed.keys():
        raise CarTraceError("Validation plan fields do not match the current plan schema")
    for field, actual in observed.items():
        if json.dumps(planned[field], sort_keys=True) != json.dumps(actual, sort_keys=True):
            raise CarTraceError(
                f"Validation plan {field} mismatch. Use the planned source, data and experiment grid."
            )
    return hashlib.sha256(content).hexdigest()


def validation_run_receipt(
    plan: dict[str, object], plan_sha256: str, run_id: str, attempt_id: str, config: TrainingConfig
) -> dict[str, object]:
    return {
        **{key: value for key, value in plan.items() if key != "runs"},
        "plan_sha256": plan_sha256,
        "run_id": run_id,
        "attempt_id": attempt_id,
        "training": asdict(config),
    }


def confirm_validation_run(
    plan_path: Path,
    observed: dict[str, object],
    run_id: str,
    output: Path,
    config: TrainingConfig,
    settings: dict[str, int],
) -> dict[str, object]:
    plan_id = verify_validation_plan(plan_path, observed)
    runs = observed["runs"]
    assert isinstance(runs, dict)
    if run_id not in runs:
        raise CarTraceError("Unknown validation run ID. Choose an ID from the plan")
    if runs[run_id] != asdict(config) or settings != observed["settings"]:
        raise CarTraceError("Training settings do not match the selected validation run")
    name = re.fullmatch(re.escape(run_id) + r"-attempt-([0-9]+)", output.name)
    if name is None or not name[1].lstrip("0"):
        raise CarTraceError(
            f"Output directory must be named {run_id}-attempt-NN with a positive attempt"
        )
    return validation_run_receipt(observed, plan_id, run_id, output.name, config)
