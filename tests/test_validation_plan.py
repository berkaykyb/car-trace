import json
from functools import partial
from pathlib import Path
from typing import Any
from zipfile import ZipFile

import numpy as np
import pytest
import yaml

from nive import cli, validation_grid, validation_plan
from nive.cache import save_feature_cache, select_partition
from nive.data import Split, SplitSize, open_nive_archive
from nive.encoder import OSNET_SHA384, PREPROCESS_ID, EncoderProfile
from nive.errors import CarTraceError


def test_default_grid_matches_the_validation_protocol() -> None:
    settings, runs, _ = validation_plan._read_grid(cli.DEFAULT_GRID)
    assert tuple(runs) == tuple(
        f"grid-{index:02d}-seed-{seed}" for index in range(1, 5) for seed in (42, 73, 101)
    )
    assert [
        (
            runs[f"grid-{index:02d}-seed-42"].learning_rate,
            runs[f"grid-{index:02d}-seed-42"].temperature,
        )
        for index in range(1, 5)
    ] == [(0.001, 0.07), (0.001, 0.10), (0.0003, 0.07), (0.0003, 0.10)]
    assert all(config.steps == 300 and config.identities == 64 for config in runs.values())
    assert settings == {
        "split_seed": 42,
        "validation_ids": 140,
        "validation_every": 30,
        "checkpoint_every": 30,
    }


def test_planned_training_rejects_mismatches_before_creating_attempt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    archive_path = tmp_path / "synthetic.zip"
    with ZipFile(archive_path, "w") as archive:
        for identity in range(6):
            for view in ("EN", "S"):
                archive.writestr(f"NiVe1303/train/{identity}/{view}_fit.jpg", b"catalog fixture")
        archive.writestr("NiVe1303/test/query/100/EN_query.jpg", b"catalog fixture")
        archive.writestr("NiVe1303/test/gallery/100/S_gallery.jpg", b"catalog fixture")
    with open_nive_archive(archive_path, expected_sha256=None) as archive:
        train = select_partition(archive.catalog(), "train")
        archive_id = archive.sha256
    monkeypatch.setattr(
        cli, "open_nive_archive", partial(open_nive_archive, expected_sha256=archive_id)
    )
    monkeypatch.setattr(
        cli,
        "NIVE1303_SIZES",
        {
            Split.TRAIN: SplitSize(12, 6),
            Split.QUERY: SplitSize(1, 1),
            Split.GALLERY: SplitSize(1, 1),
        },
    )
    monkeypatch.setattr(
        validation_plan, "_source", lambda: {"commit": "test", "lock_sha256": "test"}
    )
    features = np.random.default_rng(71).normal(size=(len(train), 512)).astype(np.float32)
    train_cache = tmp_path / "train.npz"
    profile = EncoderProfile(OSNET_SHA384, PREPROCESS_ID, "test-runtime", "CPU", "f32", ("MVN",))
    save_feature_cache(
        train_cache,
        features,
        train,
        archive_sha256=archive_id,
        partition="train",
        profile=profile,
    )
    grid = tmp_path / "grid.yaml"
    grid_data = {
        "schema_version": 1,
        "validation_ids": 2,
        "split_seed": 42,
        "validation_every": 2,
        "checkpoint_every": 2,
        "training": {"steps": 3, "identities": 2, "frames": 2, "weight_decay": 0.001, "threads": 1},
        "seeds": [42, 73],
        "cells": [
            {"learning_rate": 0.001, "temperature": 0.07},
            {"learning_rate": 0.0003, "temperature": 0.07},
        ],
    }
    grid.write_text(yaml.safe_dump(grid_data), encoding="utf-8")
    plan = tmp_path / "validation-plan.json"
    inputs = ["--archive", str(archive_path), "--cache", str(train_cache), "--grid", str(grid)]
    assert cli.main(["plan-validation", *inputs, "--output", str(plan)]) == 0
    original = plan.read_bytes()
    manifest = json.loads(capsys.readouterr().out)
    assert manifest == json.loads(original)
    assert len(manifest["runs"]) == 4
    assert cli.main(["plan-validation", *inputs, "--output", str(plan)]) == 1
    assert "output exists" in capsys.readouterr().err and plan.read_bytes() == original

    run_id = "grid-01-seed-42"
    directory = tmp_path / f"{run_id}-attempt-01"
    command = [
        "train-dev",
        *inputs,
        "--plan",
        str(plan),
        "--run-id",
        run_id,
        "--output",
        str(directory),
        "--steps",
        "3",
        "--identities",
        "2",
        "--frames",
        "2",
        "--threads",
        "1",
        "--validation-ids",
        "2",
        "--validation-every",
        "2",
        "--checkpoint-every",
        "2",
    ]
    assert cli.main([*command, "--seed", "73"]) == 1
    assert "settings do not match" in capsys.readouterr().err and not directory.exists()
    for role in ("fit", "query", "gallery"):
        altered = json.loads(original)
        altered["split"][role]["keys_sha256"] = "0" * 64
        plan.write_text(json.dumps(altered), encoding="utf-8")
        assert cli.main(command) == 1
        assert "Validation plan split mismatch" in capsys.readouterr().err
        assert not directory.exists()

    plan.write_bytes(original)
    other_cache = tmp_path / "different-train.npz"
    save_feature_cache(
        other_cache, -features, train, archive_sha256=archive_id, partition="train", profile=profile
    )
    assert cli.main([*command, "--cache", str(other_cache)]) == 1
    assert "Validation plan features_sha256 mismatch" in capsys.readouterr().err
    assert not directory.exists()
    assert cli.main(command) == 0
    assert json.loads(capsys.readouterr().out)["steps"] == 3
    attempt = json.loads((directory / "validation_run.json").read_text(encoding="utf-8"))
    assert attempt["run_id"] == run_id and attempt["attempt_id"] == directory.name
    assert attempt["split"] == manifest["split"]
    assert attempt["training"] == manifest["runs"][run_id]
    assert cli.main(command) == 1
    assert json.loads((directory / "validation_run.json").read_text(encoding="utf-8")) == attempt

    original_run = validation_grid.run_development

    def fail_one_recipe(path: Path, *args: Any, **kwargs: Any) -> dict[str, object]:
        if path.name == "grid-01-seed-73-attempt-01":
            raise CarTraceError("Synthetic training failure")
        return original_run(path, *args, **kwargs)

    monkeypatch.setattr(validation_grid, "run_development", fail_one_recipe)
    grid_output = tmp_path / "batch"
    batch = ["run-validation", *inputs, "--plan", str(plan), "--output", str(grid_output)]
    altered = json.loads(original)
    altered["split"]["fit"]["keys_sha256"] = "0" * 64
    plan.write_text(json.dumps(altered), encoding="utf-8")
    assert cli.main(batch) == 1
    assert "Validation plan split mismatch" in capsys.readouterr().err
    assert not grid_output.exists()
    plan.write_bytes(original)

    assert cli.main(batch) == 1
    summary = json.loads(capsys.readouterr().out)
    assert summary == json.loads((grid_output / "grid_summary.json").read_text(encoding="utf-8"))
    assert summary["failed"] == 1
    assert [row["exit_code"] for row in summary["attempts"]] == [0, 1, 0, 0]
    for row in summary["attempts"]:
        name = row["attempt_id"]
        assert row == json.loads((grid_output / f"{name}-status.json").read_text(encoding="utf-8"))
        if row["exit_code"] == 0:
            assert (grid_output / name / "loss.csv").is_file()
            assert (grid_output / name / "validation.csv").is_file()
    assert cli.main(batch) == 1
    assert "output already exists" in capsys.readouterr().err
