"""Execute a verified validation grid and retain the outcome of each attempt."""

from __future__ import annotations

import csv
import json
from math import isfinite
from pathlib import Path
from typing import Any, cast

from nive.cache import FeatureCache
from nive.data import ImageRecord
from nive.development import run_development
from nive.errors import CarTraceError
from nive.training import TrainingConfig
from nive.validation_plan import validation_run_receipt, verify_validation_plan


def _check_trace(path: Path, steps: list[int], fields: tuple[str, ...]) -> None:
    try:
        with path.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        if [int(row["step"]) for row in rows] != steps or any(
            not isfinite(float(row[field])) for row in rows for field in fields
        ):
            raise CarTraceError(f"Incomplete or non-finite step history in {path.name}")
    except (OSError, UnicodeError, ValueError, TypeError, KeyError, csv.Error) as exc:
        raise CarTraceError(f"Cannot verify step history in {path.name}") from exc


def _write_result(path: Path, value: object) -> None:
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, allow_nan=False)
        handle.write("\n")


def run_validation_grid(
    output: Path,
    plan_path: Path,
    observed: dict[str, object],
    train_rows: tuple[ImageRecord, ...],
    cache: FeatureCache,
) -> dict[str, object]:
    """Run one attempt per planned recipe in a new directory."""
    plan_id = verify_validation_plan(plan_path, observed)
    settings = cast(dict[str, int], observed["settings"])
    planned_runs = cast(dict[str, dict[str, Any]], observed["runs"])
    runs = [(run_id, TrainingConfig(**raw)) for run_id, raw in planned_runs.items()]
    try:
        output.mkdir(parents=True, exist_ok=False)
    except FileExistsError as exc:
        raise CarTraceError(
            "Validation grid output already exists. Choose a new directory"
        ) from exc
    attempts: list[dict[str, object]] = []
    for run_id, config in runs:
        attempt = output / f"{run_id}-attempt-01"
        status: dict[str, object] = {"run_id": run_id, "attempt_id": attempt.name}
        try:
            run_development(
                attempt,
                cache.features,
                train_rows,
                feature_id=str(cache.manifest["features_sha256"]),
                validation_ids=settings["validation_ids"],
                split_seed=settings["split_seed"],
                config=config,
                validation_every=settings["validation_every"],
                checkpoint_every=settings["checkpoint_every"],
                planned_run=validation_run_receipt(observed, plan_id, run_id, attempt.name, config),
            )
            interval = settings["validation_every"]
            validation_steps = sorted({*range(interval, config.steps, interval), config.steps})
            _check_trace(
                attempt / "loss.csv", list(range(1, config.steps + 1)), ("loss", "gradient_norm")
            )
            _check_trace(attempt / "validation.csv", validation_steps, ("rank1", "rank5", "mrr"))
        except KeyboardInterrupt:
            status.update(exit_code=130, reason="Training interrupted")
            raise
        except CarTraceError as exc:
            status.update(exit_code=1, reason=str(exc))
        except OSError as exc:
            status.update(exit_code=1, reason=f"I/O error ({exc.errno})")
        except RuntimeError:
            status.update(exit_code=1, reason="Training runtime error")
        else:
            status["exit_code"] = 0
        finally:
            if "exit_code" in status:
                _write_result(output / f"{attempt.name}-status.json", status)
        attempts.append(status)
    result: dict[str, object] = {
        "plan_sha256": plan_id,
        "attempts": attempts,
        "failed": sum(status["exit_code"] != 0 for status in attempts),
    }
    _write_result(output / "grid_summary.json", result)
    return result
