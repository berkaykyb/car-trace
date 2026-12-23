import hashlib
import json
from pathlib import Path

import numpy as np
import pytest
import torch
import yaml

from nive.cache import FeatureCache
from nive.data import ImageRecord, Split
from nive.errors import CarTraceError
from nive.evaluation import RankSummary
from nive.splits import make_development_split
from nive.training import TrainingConfig, train_projection
from nive.transforms import fit_center, select_rows
from tools.rank1 import (
    CONFIG,
    Variant,
    batch_hard,
    fit_selected,
    make_head,
    measure,
    select_winner,
    train_head,
    variants,
)


def test_hard_pairs_exclude_self_and_use_nearest_impostor() -> None:
    z = torch.tensor([[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, 1.0]], requires_grad=True)
    loss = batch_hard(z, torch.tensor([0, 0, 1, 1]), 0.2)
    assert loss.item() == pytest.approx((0.2 + 1.2 + 0.2 + 1.2) / 4)
    loss.backward()
    assert z.grad is not None and torch.isfinite(z.grad).all()
    for labels in ([0, 0, 0, 0], [0, 1, 1, 1]):
        with pytest.raises(CarTraceError):
            batch_hard(z, torch.tensor(labels), 0.2)


def test_rank1_grid() -> None:
    raw = yaml.safe_load(CONFIG.read_bytes())
    grid = variants(raw)
    assert len({v.name for v in grid}) == 14
    z = torch.randn(3, 512)
    for v in grid:
        result = make_head(v)(z)
        assert result.shape == (3, v.width)
        if v.head == "identity_init":
            torch.testing.assert_close(z, result)
    for invalid in (
        {"widths": [256, 256]},
        {"cosine_margin": float("nan")},
        {"heads": ["unknown"]},
    ):
        with pytest.raises(CarTraceError):
            variants(raw | invalid)


def test_selection_prioritizes_first_hit_then_fifth_then_order() -> None:
    a = RankSummary(10, 4, 10, 0.4, 1, 0.6)
    b = RankSummary(10, 6, 7, 0.6, 0.7, 0.65)
    c = RankSummary(10, 6, 8, 0.6, 0.8, 0.7)
    assert select_winner({"a": [a], "b": [b], "c": [c], "d": [c]}) == "c"


@pytest.mark.parametrize("objective", ["supcon", "batch_hard"])
def test_training_parity_and_isolation(tmp_path: Path, objective: str) -> None:
    rows = tuple(
        ImageRecord(f"{i}.jpg", Split.TRAIN, i // 4, ("EN", "S")[i % 2], i) for i in range(36)
    )
    split = make_development_split(rows, validation_ids=3)
    features = np.random.default_rng(43).normal(size=(36, 512)).astype(np.float32)
    center = fit_center(features, split.fit)
    config = TrainingConfig(steps=3, identities=4, threads=torch.get_num_threads())
    v = Variant("mlp", 128, objective, 0.2)
    inputs = torch.from_numpy(center.transform(select_rows(features, split.fit)))
    model, losses = train_head(inputs, split.fit, config, v)
    assert len(losses) == 3 and np.isfinite(losses).all()
    if objective == "supcon":
        base, trace = train_projection(features, split.fit, center, config)
        assert losses == pytest.approx([step.loss for step in trace])
        torch.testing.assert_close(model(inputs), base.layers(inputs))
    with pytest.raises(CarTraceError):
        train_head(torch.from_numpy(features), split.fit, config, v)
    with pytest.raises(CarTraceError):
        train_head(inputs, split.fit[:-1] + split.gallery[:1], config, v)
    result = measure(tmp_path, model, split, FeatureCache(features, (), {}), center, v, config.seed)
    assert result.queries == len(split.query)
    state = torch.load(tmp_path / "head.pt", weights_only=True)
    restored = make_head(Variant(**state["variant"])).eval()
    restored.load_state_dict(state["head"])
    torch.testing.assert_close(model(inputs), restored(inputs))


def test_demo_refit_and_no_overwrite(tmp_path: Path) -> None:
    rows = tuple(
        ImageRecord(f"{i}.jpg", Split.TRAIN, i // 2, ("EN", "S")[i % 2], i) for i in range(12)
    )
    features = np.random.default_rng(13).normal(size=(12, 512)).astype(np.float32)
    cache = FeatureCache(features, (), {})
    v = Variant("identity_init", 512, "batch_hard", 0.2)
    config = TrainingConfig(steps=2, identities=3, frames=2)
    path = tmp_path / "demo"
    fit_selected(path, rows, cache, config, v, {})
    manifest = json.loads((path / "manifest.json").read_bytes())
    assert manifest["fit_vehicles"] == 6 and manifest["fit_rows"] == 12
    assert (
        manifest["checkpoint_sha256"] == hashlib.sha256((path / "head.pt").read_bytes()).hexdigest()
    )
    with pytest.raises(FileExistsError):
        fit_selected(path, rows, cache, config, v, {})
