import csv
import json
import math
from dataclasses import replace
from functools import partial
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest
import torch
from PIL import Image

from nive import cli, development
from nive.cache import save_feature_cache, select_partition
from nive.checkpoint import load_projection
from nive.data import ImageRecord, Split, SplitSize, open_nive_archive
from nive.encoder import OSNET_SHA384, PREPROCESS_ID, EncoderProfile
from nive.errors import CarTraceError
from nive.learning_check import check_learning
from nive.model import ProjectionHead, supervised_contrastive_loss
from nive.reporting import read_evaluation_run
from nive.retrieval import FloatArray
from nive.splits import make_development_split
from nive.training import (
    PKSampler,
    TrainingConfig,
    project,
    train_full_projection,
    train_projection,
)
from nive.transforms import FitCenter, fit_center


def records(identities: int) -> tuple[ImageRecord, ...]:
    return tuple(
        ImageRecord(
            f"NiVe1303/train/{identity}/{view}_{frame}.jpg", Split.TRAIN, identity, view, row
        )
        for row, (identity, view, frame) in enumerate(
            (identity, view, frame)
            for identity in range(identities)
            for view in ("EN", "S")
            for frame in range(2)
        )
    )


def test_sampler_reference_batch_sizes_balance_views_and_repeat_seed() -> None:
    fit = records(70)
    first = PKSampler(fit, seed=11).sample()
    second = PKSampler(fit, seed=11).sample()
    np.testing.assert_array_equal(first.indices, second.indices)
    labels, counts = np.unique(first.labels, return_counts=True)
    assert len(first.indices) == 256 and len(labels) == 64
    assert all(count == 4 for count in counts)
    mask = first.labels[:, None] == first.labels[None, :]
    assert (mask.sum(axis=1) - 1 == 3).all()
    assert ((~mask).sum(axis=1) == 252).all()

    balanced = PKSampler(fit, seed=11, avoid_repeat=True).sample()
    assert balanced.repeated_frames == 0
    for start in range(0, 256, 4):
        assert {fit[index].view_code for index in balanced.indices[start : start + 4]} == {
            "EN",
            "S",
        }
    repeated = PKSampler(fit, identities=2, frames=5, avoid_repeat=True).sample()
    assert repeated.repeated_frames == 2


def test_supcon_matches_manual_formula_and_has_finite_gradients() -> None:
    equal = torch.tensor([[1.0, 0.0]] * 4)
    ids = torch.tensor([1, 1, 9, 9])
    assert supervised_contrastive_loss(equal, ids, 0.07).item() == pytest.approx(math.log(3))

    values = torch.tensor([[1.0, 0.0], [0.8, 0.6], [-1.0, 0.0], [-0.8, -0.6]], requires_grad=True)
    tau = 0.2
    scores = (values @ values.T / tau).detach()
    expected = (
        sum(
            math.log(sum(math.exp(float(scores[i, j])) for j in range(4) if i != j))
            - float(scores[i, i ^ 1])
            for i in range(4)
        )
        / 4
    )
    loss = supervised_contrastive_loss(values, ids, tau)
    assert loss.item() == pytest.approx(expected, abs=1e-6)
    loss.backward()
    assert values.grad is not None and torch.isfinite(values.grad).all()
    with pytest.raises(CarTraceError, match="same-vehicle positive"):
        supervised_contrastive_loss(values.detach(), torch.arange(4), tau)


def test_projection_parameters_and_deterministic_cpu_training() -> None:
    full = ProjectionHead()
    assert sum(parameter.numel() for parameter in full.parameters()) == 164_352
    assert (
        sum(parameter.numel() for parameter in ProjectionHead(linear=True).parameters()) == 65_536
    )
    assert any(name.endswith("running_mean") for name, _ in full.named_buffers())
    fit = records(4)
    raw = np.random.default_rng(3).normal(size=(len(fit), 512)).astype(np.float32)
    original = raw.copy()
    center = fit_center(raw, fit)
    config = TrainingConfig(steps=2, identities=3, frames=2, seed=5, threads=1)
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(5)
        initial = ProjectionHead()
    head_a, trace_a = train_projection(raw, fit, center, config)
    head_b, trace_b = train_projection(raw, fit, center, config)

    assert trace_a == trace_b
    assert all(step.gradient_norm > 0 for step in trace_a)
    for left, right in zip(head_a.parameters(), head_b.parameters(), strict=True):
        torch.testing.assert_close(left, right, rtol=0, atol=0)
    assert any(
        not torch.equal(before, after)
        for before, after in zip(initial.parameters(), head_a.parameters(), strict=True)
    )
    np.testing.assert_array_equal(raw, original)
    head_a.train()
    before_eval = {name: value.clone() for name, value in head_a.named_buffers()}
    features = project(head_a, raw, center)
    assert features.shape == (len(fit), 128) and head_a.training
    np.testing.assert_allclose(np.linalg.norm(features, axis=1), 1, atol=1e-6)
    linear = project(ProjectionHead(linear=True), raw, center, center_inputs=False)
    assert linear.shape == features.shape
    np.testing.assert_allclose(np.linalg.norm(linear, axis=1), 1, atol=1e-6)
    for name, value in head_a.named_buffers():
        torch.testing.assert_close(value, before_eval[name], rtol=0, atol=0)
    with pytest.raises(CarTraceError, match="does not belong"):
        train_projection(raw, fit[::-1], center, config)
    with pytest.raises(CarTraceError, match="only fit training"):
        fit_center(raw, (ImageRecord("query.jpg", Split.QUERY, 4, "N", 0),))


def test_development_validation_preserves_batch_norm_between_updates(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    training = records(6)
    features = np.random.default_rng(9).normal(size=(len(training), 512)).astype(np.float32)
    config = TrainingConfig(steps=31, identities=3, frames=2, threads=1)
    validation_at: list[int] = []

    def inspect_projection(
        model: ProjectionHead, raw: FloatArray, center: FitCenter, *, center_inputs: bool
    ) -> FloatArray:
        buffers = {name: value.clone() for name, value in model.named_buffers()}
        was_training = model.training
        if was_training:
            validation_at.append(int(buffers["layers.1.num_batches_tracked"].item()))

        def check_mode(module: torch.nn.Module, inputs: tuple[torch.Tensor, ...]) -> None:
            assert not module.training and torch.is_inference_mode_enabled()

        with model.register_forward_pre_hook(check_mode):
            projected = project(model, raw, center, center_inputs=center_inputs)
        assert model.training == was_training
        for name, value in model.named_buffers():
            torch.testing.assert_close(value, buffers[name], rtol=0, atol=0)
        return projected

    monkeypatch.setattr(development, "project", inspect_projection)
    directory = tmp_path / "development"
    development.run_development(
        directory, features, training, feature_id="synthetic", validation_ids=2, config=config
    )
    assert validation_at == [30, 30, 31, 31]
    with (directory / "validation.csv").open(encoding="utf-8", newline="") as handle:
        assert [int(row["step"]) for row in csv.DictReader(handle)] == [30, 31]


def test_full_training_uses_all_train_rows_without_validation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    training = records(3)
    features = np.random.default_rng(7).normal(size=(len(training), 512)).astype(np.float32)
    config = TrainingConfig(steps=3, identities=3, frames=2, threads=1)

    original_forward = ProjectionHead.forward

    def train_only(model: ProjectionHead, inputs: torch.Tensor) -> torch.Tensor:
        assert model.training and torch.is_grad_enabled()
        return original_forward(model, inputs)

    monkeypatch.setattr(ProjectionHead, "forward", train_only)
    model, center, trace = train_full_projection(features, training, config)
    assert center.identity == fit_center(features, training).identity
    assert len(trace) == config.steps
    assert model.state_dict()["layers.1.num_batches_tracked"].item() == config.steps
    assert not model.training
    invalid = (*training[:-1], replace(training[-1], split=Split.QUERY))
    with pytest.raises(CarTraceError, match="only fit training"):
        train_full_projection(features, invalid, config)


def test_fixed_group_learning_ignores_held_out_features() -> None:
    training = records(6)
    features = np.random.default_rng(4).normal(size=(len(training), 512)).astype(np.float32)
    split = make_development_split(training, validation_ids=2)
    config = TrainingConfig(steps=12, identities=3, frames=2, threads=1)
    held_out = features.copy()
    held_out[[row.row_index for row in (*split.query, *split.gallery)]] = np.nan

    initial = check_learning(features, training, config, feature_id="synthetic", validation_ids=2)
    repeated = check_learning(held_out, training, config, feature_id="synthetic", validation_ids=2)
    assert initial == repeated
    assert initial["rows"] == 6


def test_fixed_group_learning_fails_if_features_only_encode_the_view() -> None:
    training = records(6)
    features = np.zeros((len(training), 512), dtype=np.float32)
    for row in training:
        features[row.row_index, int(row.view_code == "S")] = 1
    config = TrainingConfig(steps=12, identities=3, frames=2, threads=1)

    with pytest.raises(CarTraceError, match="did not beat uniform matching loss"):
        check_learning(features, training, config, feature_id="synthetic", validation_ids=2)


def test_development_run_writes_comparable_artifacts_and_safe_checkpoint(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    archive_path = tmp_path / "synthetic.zip"
    payload = BytesIO()
    Image.new("RGB", (256, 256)).save(payload, "JPEG")
    with ZipFile(archive_path, "w") as archive:
        for image_key in (
            *(row.image_key for row in records(8)),
            "NiVe1303/test/query/999/EN_query.jpg",
            "NiVe1303/test/gallery/999/S_gallery.jpg",
        ):
            archive.writestr(image_key, payload.getvalue())
    with open_nive_archive(archive_path, expected_sha256=None) as archive:
        train = select_partition(archive.catalog(), "train")
        archive_id = archive.sha256
    raw = np.random.default_rng(9).normal(size=(len(train), 512)).astype(np.float32)
    train_cache = tmp_path / "train.npz"
    save_feature_cache(
        train_cache,
        raw,
        train,
        archive_sha256=archive_id,
        partition="train",
        profile=EncoderProfile(OSNET_SHA384, PREPROCESS_ID, "test-runtime", "CPU", "f32", ("MVN",)),
    )
    monkeypatch.setattr(
        cli, "open_nive_archive", partial(open_nive_archive, expected_sha256=archive_id)
    )
    monkeypatch.setattr(
        cli,
        "NIVE1303_SIZES",
        {
            Split.TRAIN: SplitSize(32, 8),
            Split.QUERY: SplitSize(1, 1),
            Split.GALLERY: SplitSize(1, 1),
        },
    )
    directory = tmp_path / "synthetic-dev"
    inputs = ["--archive", str(archive_path), "--cache", str(train_cache)]
    common = [*inputs, "--output", str(directory)]
    args = ["--validation-ids", "3", "--steps", "3", "--identities", "3", "--frames", "2"]
    assert cli.main(["train-dev", *common, *args, "--threads", "1", "--validation-every", "2"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["steps"] == 3
    split = make_development_split(train, validation_ids=3)
    expected_keys = tuple(row.image_key for row in split.query)
    for method in "ABC":
        run = read_evaluation_run(directory / method)
        assert tuple(row.truth.image_key for row in run.ranks) == expected_keys
        assert all(row.truth.vehicle_id != 999 for row in run.ranks)
        replay = tmp_path / f"replay-{method}"
        evaluation = [
            "evaluate",
            "--archive",
            str(archive_path),
            "--train-cache",
            str(train_cache),
            "--validation-ids",
            "3",
            "--method",
            method,
        ]
        if method == "C":
            evaluation += ["--checkpoint", str(directory / "nive_mlp.pt")]
        assert cli.main([*evaluation, "--output", str(replay)]) == 0
        assert (replay / "predictions.csv").read_bytes() == (
            directory / method / "predictions.csv"
        ).read_bytes()
        assert read_evaluation_run(replay).metrics == run.metrics
        capsys.readouterr()

    checkpoint = torch.load(directory / "nive_mlp.pt", map_location="cpu", weights_only=True)
    assert checkpoint["fit_sha256"] == fit_center(raw, split.fit).fit_sha256
    center = fit_center(raw, split.fit)
    restored = load_projection(
        directory / "nive_mlp.pt", center, feature_id=checkpoint["feature_id"], center_inputs=True
    )
    assert not restored.training
    with pytest.raises(CarTraceError, match="metadata"):
        load_projection(
            directory / "nive_mlp.pt", center, feature_id="different-fixture", center_inputs=True
        )
    with pytest.raises(CarTraceError, match="metadata"):
        load_projection(
            directory / "nive_mlp.pt",
            center,
            feature_id=checkpoint["feature_id"],
            center_inputs=True,
            linear=True,
        )
    broken = directory / "broken.pt"
    broken.write_bytes(b"incomplete")
    with pytest.raises(CarTraceError, match="Cannot load"):
        load_projection(broken, center, feature_id=checkpoint["feature_id"], center_inputs=True)
    with (directory / "validation.csv").open(encoding="utf-8", newline="") as handle:
        assert [int(row["step"]) for row in csv.DictReader(handle)] == [2, 3]
    assert json.loads((directory / "development.json").read_text(encoding="utf-8"))["steps"] == 3

    common_args = [
        "--archive",
        str(archive_path),
        "--cache",
        str(train_cache),
        "--validation-ids",
        "3",
        "--steps",
        "5",
        "--identities",
        "3",
        "--frames",
        "2",
        "--threads",
        "1",
        "--validation-every",
        "2",
    ]
    resumed = tmp_path / "resumed"
    uninterrupted = tmp_path / "uninterrupted"
    assert (
        cli.main(
            [
                "train-dev",
                *common_args,
                "--output",
                str(resumed),
                "--resume",
                str(directory / "resume.pt"),
            ]
        )
        == 0
    )
    assert cli.main(["train-dev", *common_args, "--output", str(uninterrupted)]) == 0
    assert (resumed / "loss.csv").read_bytes() == (uninterrupted / "loss.csv").read_bytes()
    assert (resumed / "validation.csv").read_bytes() == (
        uninterrupted / "validation.csv"
    ).read_bytes()
    assert (resumed / "C" / "predictions.csv").read_bytes() == (
        uninterrupted / "C" / "predictions.csv"
    ).read_bytes()
    resumed_weights = torch.load(resumed / "nive_mlp.pt", map_location="cpu", weights_only=True)
    uninterrupted_weights = torch.load(
        uninterrupted / "nive_mlp.pt", map_location="cpu", weights_only=True
    )
    for key, tensor in resumed_weights["state_dict"].items():
        torch.testing.assert_close(tensor, uninterrupted_weights["state_dict"][key], rtol=0, atol=0)
    assert (
        cli.main(
            [
                "train-dev",
                *common_args,
                "--output",
                str(tmp_path / "invalid"),
                "--resume",
                str(directory / "resume.pt"),
                "--temperature",
                "0.2",
            ]
        )
        == 1
    )
    assert "does not match the fit features, recipe, or runtime" in capsys.readouterr().err

    diagnostic_args = ["check-learning", *inputs, "--validation-ids", "3", "--threads", "1"]
    assert cli.main(diagnostic_args) == 0
    diagnostic = json.loads(capsys.readouterr().out)
    assert diagnostic["run_kind"] == "fit_learning_check"
    assert diagnostic["rows"] == 8
    assert diagnostic["last_loss"] < diagnostic["first_loss"]
    assert diagnostic["last_loss"] < diagnostic["uniform_loss"]
    assert cli.main([*diagnostic_args, "--identities", "6"]) == 1
    error = capsys.readouterr()
    assert "needs 6 fit vehicles with two views; found 5" in error.err
    assert not error.out
