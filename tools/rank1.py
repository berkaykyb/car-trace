"""Compare heads on NiVe1303 development data or fit the frozen V2 demo recipe."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, cast

import torch
import yaml  # type: ignore[import-untyped]
from torch import Tensor, nn
from torch.nn import functional as F

from nive.assessment import query_truths, rank_catalog
from nive.cache import FeatureCache, read_feature_cache, select_partition
from nive.data import (
    NIVE1303_SIZES,
    ImageRecord,
    catalog_sha256,
    open_nive_archive,
    validate_catalog,
)
from nive.errors import CarTraceError
from nive.evaluation import RankSummary
from nive.model import INPUT_FEATURES, supervised_contrastive_loss
from nive.protocol import read_test_protocol
from nive.reporting import RunMetadata, read_evaluation_run, write_evaluation_run
from nive.retrieval import EmbeddingSpace, FloatArray, normalize_embeddings
from nive.splits import DEVELOPMENT_PROTOCOL, DevelopmentSplit, make_development_split
from nive.training import PKSampler, TrainingConfig
from nive.transforms import FitCenter, fit_center, select_rows
from nive.validation_plan import build_validation_plan

CONFIG = Path("configs/experiments/rank1.yaml")
GRID = Path("configs/experiments/grid.yaml")
FINAL = Path("configs/experiments/final.yaml")
SELECTION = Path("configs/experiments/rank1.selected.yaml")


@dataclass(frozen=True)
class Variant:
    head: str
    width: int
    objective: str
    margin: float

    @property
    def name(self) -> str:
        return f"{self.head}-{self.width}-{self.objective}"


def variants(raw: dict[str, Any]) -> list[Variant]:
    options: dict[str, set[str] | set[int]] = {
        "heads": {"mlp", "linear", "identity_init"},
        "widths": {128, 256, 512},
        "objectives": {"supcon", "batch_hard"},
    }
    if not isinstance(raw, dict) or raw.keys() != options.keys() | {"base_cell", "cosine_margin"}:
        raise CarTraceError("Invalid Rank-1 grid fields")
    for key, allowed in options.items():
        values = raw[key]
        if (
            not isinstance(values, list)
            or not values
            or any(type(v) not in (str, int) or v not in allowed for v in values)
            or len(set(values)) != len(values)
        ):
            raise CarTraceError(f"Use unique supported values for {key}")
    margin = raw["cosine_margin"]
    if raw["base_cell"] != "grid-01" or type(margin) not in (float, int) or not 0 < margin < 2:
        raise CarTraceError("Use grid-01 and a cosine margin between 0 and 2")
    if "identity_init" in raw["heads"] and INPUT_FEATURES not in raw["widths"]:
        raise CarTraceError("Identity initialization requires a square projection")
    return [
        Variant(head, width, objective, margin)
        for head in raw["heads"]
        for width in raw["widths"]
        if head != "identity_init" or width == INPUT_FEATURES
        for objective in raw["objectives"]
    ]


def make_head(v: Variant) -> nn.Module:
    if v.head == "mlp":
        return nn.Sequential(
            nn.Linear(INPUT_FEATURES, 256, bias=False),
            nn.BatchNorm1d(256),
            nn.GELU(),
            nn.Linear(256, v.width, bias=False),
        )
    layer = nn.Linear(INPUT_FEATURES, v.width, bias=False)
    if v.head == "identity_init":
        nn.init.eye_(layer.weight)
    return layer


def batch_hard(z: Tensor, labels: Tensor, margin: float) -> Tensor:
    """Mean cosine triplet loss on unit [N, D] rows and matching [N] identities."""
    if z.ndim != 2 or len(z) < 2 or labels.shape != (len(z),) or not 0 < margin < 2:
        raise CarTraceError("Invalid triplet batch or margin")
    same = labels[:, None] == labels[None, :]
    positives = same & ~torch.eye(len(z), device=z.device, dtype=torch.bool)
    if not positives.any(1).all() or same.all(1).any():
        raise CarTraceError("Each anchor needs a different positive row and a negative")
    scores = z @ z.T
    hardest_positive = scores.masked_fill(~positives, torch.inf).amin(1)
    hardest_negative = scores.masked_fill(same, -torch.inf).amax(1)
    return (hardest_negative - hardest_positive + margin).relu().mean()


def train_head(
    fit_inputs: Tensor, fit: tuple[ImageRecord, ...], config: TrainingConfig, variant: Variant
) -> tuple[nn.Module, list[float]]:
    """Fit a CPU head on centered [len(fit), 512] rows in sampler order."""
    if fit_inputs.shape != (len(fit), INPUT_FEATURES):
        raise CarTraceError("Supply only centered fit rows in catalog order")
    sampler = PKSampler(
        fit,
        identities=config.identities,
        frames=config.frames,
        seed=config.seed,
        avoid_repeat=config.avoid_repeat,
    )
    losses = []
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(config.seed)
        model = make_head(variant)
        optimizer = torch.optim.AdamW(
            model.parameters(), lr=config.learning_rate, weight_decay=config.weight_decay
        )
        for step in range(1, config.steps + 1):
            batch = sampler.sample()
            optimizer.zero_grad(set_to_none=True)
            labels = torch.from_numpy(batch.labels)
            z = F.normalize(model(fit_inputs[torch.from_numpy(batch.indices)]), dim=1)
            loss = (
                batch_hard(z, labels, variant.margin)
                if variant.objective == "batch_hard"
                else supervised_contrastive_loss(z, labels, config.temperature)
            )
            if not math.isfinite(loss.item()):
                raise CarTraceError(f"{variant.name}: non-finite loss at step {step}")
            torch.autograd.backward(loss)
            nn.utils.get_total_norm(
                [p.grad for p in model.parameters() if p.grad is not None], error_if_nonfinite=True
            )
            optimizer.step()
            losses.append(float(loss.item()))
    return model.eval(), losses


def save_json(path: Path, value: object) -> None:
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, allow_nan=False)


def save_head(
    directory: Path,
    model: nn.Module,
    center: FitCenter,
    variant: Variant,
    seed: int,
) -> str:
    checkpoint = directory / "head.pt"
    torch.save(
        {
            "head": model.state_dict(),
            "mean": torch.from_numpy(center.mean.copy()),
            "variant": asdict(variant),
            "seed": seed,
            "center_id": center.identity,
        },
        checkpoint,
    )
    return hashlib.sha256(checkpoint.read_bytes()).hexdigest()


def measure(
    directory: Path,
    model: nn.Module,
    split: DevelopmentSplit,
    cache: FeatureCache,
    center: FitCenter,
    variant: Variant,
    seed: int,
) -> RankSummary:
    digest = save_head(directory, model, center, variant, seed)
    space = EmbeddingSpace("C", f"{center.identity}:{digest}")

    @torch.inference_mode()
    def transform(raw: FloatArray) -> FloatArray:
        z = model(torch.from_numpy(center.transform(raw)))
        return normalize_embeddings(F.normalize(z, dim=1).numpy())

    ranks = rank_catalog(cache.features, split.query, split.gallery, transform, space)
    metadata = RunMetadata(
        "C", DEVELOPMENT_PROTOCOL, catalog_sha256(split.gallery), "C", space.transform_id
    )
    written = write_evaluation_run(directory / "C", metadata, query_truths(split.query), ranks)
    checked = read_evaluation_run(directory / "C", expected_protocol=DEVELOPMENT_PROTOCOL)
    if checked != written:
        raise CarTraceError(f"Rank replay mismatch for {directory.name}")
    return checked.metrics.micro


def select_winner(results: dict[str, list[RankSummary]]) -> str:
    """Equal query counts per seed. Break ties with Rank-5, then grid order."""
    return max(
        results,
        key=lambda name: (
            sum(m.rank1_hits for m in results[name]),
            sum(m.rank5_hits for m in results[name]),
        ),
    )


def fit_selected(
    output: Path,
    rows: tuple[ImageRecord, ...],
    cache: FeatureCache,
    config: TrainingConfig,
    variant: Variant,
    provenance: dict[str, object],
) -> None:
    """Refit from scratch on all train identities and verify checkpoint parity."""
    center = fit_center(cache.features, rows)
    inputs = torch.from_numpy(center.transform(select_rows(cache.features, rows)))
    output.mkdir(parents=True, exist_ok=False)
    model, losses = train_head(inputs, rows, config, variant)
    digest = save_head(output, model, center, variant, config.seed)
    state = torch.load(output / "head.pt", weights_only=True, map_location="cpu")
    restored = make_head(Variant(**state["variant"])).eval()
    restored.load_state_dict(state["head"])
    with torch.inference_mode():
        if not torch.equal(state["mean"], torch.from_numpy(center.mean.copy())) or not torch.equal(
            restored(inputs), model(inputs)
        ):
            raise CarTraceError("Restored V2 checkpoint differs from the trained projection")
    save_json(output / "loss.json", losses)
    save_json(
        output / "manifest.json",
        {
            **provenance,
            "fit_sha256": center.fit_sha256,
            "fit_rows": len(rows),
            "fit_vehicles": len({r.vehicle_id for r in rows}),
            "center_id": center.identity,
            "base_training": asdict(config),
            "variant": asdict(variant),
            "checkpoint_sha256": digest,
        },
    )
    print(f"Verified {variant.name}, seed {config.seed}, {len(rows)} training rows")


@dataclass(frozen=True)
class DemoProjection:
    model: nn.Module
    center: FitCenter
    checkpoint_id: str
    encoder: dict[str, object]

    @torch.inference_mode()
    def __call__(self, raw: FloatArray) -> FloatArray:
        z = self.model(torch.from_numpy(self.center.transform(raw)))
        return normalize_embeddings(F.normalize(z, dim=1).numpy())


def load_demo(root: Path) -> DemoProjection:
    """Load the selected V2 checkpoint with its full-training mean and input binding."""
    directory = root / "runs/rank1-v2-demo-42"
    checkpoint = directory / "head.pt"
    protocol = read_test_protocol(root / FINAL)
    selection = yaml.safe_load((root / SELECTION).read_bytes())
    grid = variants(yaml.safe_load((root / CONFIG).read_bytes()))
    seed = yaml.safe_load((root / FINAL).read_bytes())["demo"]["seed"]
    try:
        meta = json.loads((directory / "manifest.json").read_bytes())
        digest = hashlib.sha256(checkpoint.read_bytes()).hexdigest()
        if (
            meta["selection"] != selection
            or meta["checkpoint_sha256"] != digest
            or selection["base_recipe_sha256"] != protocol.lock_sha256
            or selection["experiment_sha256"]
            != hashlib.sha256((root / CONFIG).read_bytes()).hexdigest()
            or meta["fit_sha256"] != protocol.inputs["fit_sha256"]
            or meta["archive_sha256"] != protocol.inputs["archive_sha256"]
            or meta["features_sha256"] != protocol.inputs["train_features_sha256"]
            or meta["base_training"]["seed"] != seed
        ):
            raise CarTraceError("V2 inputs or checkpoint differ from the selected recipe")
        state = torch.load(checkpoint, map_location="cpu", weights_only=True)
        v = Variant(**state["variant"])
        mean = state["mean"]
        center = FitCenter(mean.numpy(), meta["fit_sha256"])
        if (
            v not in grid
            or v.name != selection["variant"]
            or state["variant"] != meta["variant"]
            or state["seed"] != seed
            or mean.shape != (INPUT_FEATURES,)
            or mean.dtype != torch.float32
            or not torch.isfinite(mean).all()
            or center.identity != state["center_id"]
            or center.identity != meta["center_id"]
        ):
            raise CarTraceError("V2 head or mean does not match the training manifest")
        model = make_head(v).eval()
        model.load_state_dict(state["head"])
        return DemoProjection(model, center, digest, meta["encoder"])
    except (OSError, ValueError, TypeError, KeyError, RuntimeError, AttributeError) as exc:
        raise CarTraceError(
            "Check runs/rank1-v2-demo-42 or run tools/rank1.py --fit-selected"
        ) from exc


def run(output: Path, *, full: bool = False) -> None:
    raw = yaml.safe_load(CONFIG.read_bytes())
    grid = variants(raw)
    protocol = read_test_protocol(FINAL)
    dirty = subprocess.check_output(
        [
            "git",
            "status",
            "--porcelain",
            "--",
            "tools/rank1.py",
            str(SELECTION),
            str(CONFIG),
            str(GRID),
            str(FINAL),
        ],
        text=True,
    )
    if dirty:
        raise CarTraceError("Commit the Rank-1 runner and configurations before training")
    with open_nive_archive(Path("data/raw/NiVe1303.zip")) as archive:
        archive_id = archive.sha256
        catalog = archive.catalog()
        validate_catalog(catalog, expected_sizes=NIVE1303_SIZES)
    rows = select_partition(catalog, "train")
    cache = read_feature_cache(
        Path("artifacts/features/train.npz"), rows, archive_sha256=archive_id, partition="train"
    )
    observed = {
        "archive_sha256": archive_id,
        "train_features_sha256": cache.manifest["features_sha256"],
        "fit_sha256": catalog_sha256(rows),
    }
    for field, value in observed.items():
        if value != protocol.inputs[field]:
            raise CarTraceError(f"Training input mismatch: {field}")
    plan = build_validation_plan(GRID, archive_id, rows, cache)
    settings = cast(dict[str, int], plan["settings"])
    split = make_development_split(
        rows, validation_ids=settings["validation_ids"], seed=settings["split_seed"]
    )
    configs = [
        TrainingConfig(**params)
        for name, params in cast(dict[str, dict[str, Any]], plan.pop("runs")).items()
        if name.startswith(raw["base_cell"] + "-seed-")
    ]
    locked = yaml.safe_load(FINAL.read_bytes())
    selected = locked["methods"]["selected_C"]
    if (
        configs != [TrainingConfig(**selected["training"], seed=s) for s in selected["seeds"]]
        or not configs
        or not configs[0].center_inputs
        or cast(dict[str, str], plan["source"])["lock_sha256"] != locked["source"]["lock_sha256"]
    ):
        raise CarTraceError("Grid settings, seeds or dependency lock differ from V1")
    torch.set_num_threads(configs[0].threads)
    torch.use_deterministic_algorithms(True)
    if full:
        selection = yaml.safe_load(SELECTION.read_bytes())
        if (
            selection["base_recipe_sha256"] != protocol.lock_sha256
            or selection["experiment_sha256"] != hashlib.sha256(CONFIG.read_bytes()).hexdigest()
        ):
            raise CarTraceError("Use the Rank-1 grid and base recipe from the selection record")
        matches = [v for v in grid if v.name == selection["variant"]]
        demo = [c for c in configs if c.seed == locked["demo"]["seed"]]
        if len(matches) != 1 or len(demo) != 1:
            raise CarTraceError("Expected one selected V2 variant and demo seed")
        provenance = {
            k: plan[k]
            for k in ("archive_sha256", "features_sha256", "encoder", "source", "device", "pytorch")
        }
        provenance["selection"] = selection
        fit_selected(output, rows, cache, demo[0], matches[0], provenance)
        return
    center = fit_center(cache.features, split.fit)
    inputs = torch.from_numpy(center.transform(select_rows(cache.features, split.fit)))
    output.mkdir(parents=True, exist_ok=False)
    save_json(
        output / "plan.json",
        {
            **plan,
            "variants": raw,
            "primary": "rank1",
            "tie_break": "rank5",
            "base_training": [asdict(c) for c in configs],
            "center_id": center.identity,
            "final_sha256": protocol.lock_sha256,
        },
    )
    results: dict[str, list[RankSummary]] = {}
    for variant in grid:
        metrics = []
        for config in configs:
            directory = output / f"{variant.name}-seed-{config.seed}"
            directory.mkdir()
            model, losses = train_head(inputs, split.fit, config, variant)
            save_json(directory / "loss.json", losses)
            metric = measure(directory, model, split, cache, center, variant, config.seed)
            metrics.append(metric)
            print(f"{directory.name}: {metric.rank1:.2%} / {metric.rank5:.2%}", flush=True)
        results[variant.name] = metrics
    winner = select_winner(results)
    save_json(
        output / "summary.json",
        {
            "winner": winner,
            "results": {name: [asdict(m) for m in group] for name, group in results.items()},
        },
    )
    print(f"Rank-1 winner: {winner}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--fit-selected", action="store_true", help="Fit the frozen V2 demo head on train only"
    )
    args = parser.parse_args()
    try:
        run(args.output, full=args.fit_selected)
    except (CarTraceError, OSError, subprocess.CalledProcessError, yaml.YAMLError) as exc:
        parser.exit(1, f"Rank-1 experiment: {exc}\n")
