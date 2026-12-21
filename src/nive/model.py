"""The trainable vehicle projection and its supervised contrastive objective."""

from __future__ import annotations

import math
from typing import cast

import torch
from torch import Tensor, nn
from torch.nn import functional as F

from nive.errors import CarTraceError

INPUT_FEATURES = 512
OUTPUT_FEATURES = 128
MLP_ARCHITECTURE = "linear512-bn256-gelu-linear128-l2-v1"
LINEAR_ARCHITECTURE = "linear512-linear128-l2-v1"


class ProjectionHead(nn.Module):
    def __init__(self, *, linear: bool = False) -> None:
        super().__init__()
        self.architecture = LINEAR_ARCHITECTURE if linear else MLP_ARCHITECTURE
        self.layers = (
            nn.Linear(INPUT_FEATURES, OUTPUT_FEATURES, bias=False)
            if linear
            else nn.Sequential(
                nn.Linear(INPUT_FEATURES, 256, bias=False),
                nn.BatchNorm1d(256),
                nn.GELU(),
                nn.Linear(256, OUTPUT_FEATURES, bias=False),
            )
        )

    def forward(self, vectors: Tensor) -> Tensor:
        return F.normalize(cast(Tensor, self.layers(vectors)), dim=1, eps=1e-12)


def restore_projection_weights(model: ProjectionHead, weights: object) -> None:
    reference = model.state_dict()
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


def supervised_contrastive_loss(
    embeddings: Tensor, vehicle_ids: Tensor, temperature: float
) -> Tensor:
    """Average the negative log probability of same-identity positives."""
    if not math.isfinite(temperature) or temperature <= 0:
        raise CarTraceError("Contrastive temperature must be finite and positive")
    if embeddings.ndim != 2 or len(embeddings) < 2 or vehicle_ids.shape != (len(embeddings),):
        raise CarTraceError("Contrastive loss needs a feature and vehicle ID per batch row")
    if vehicle_ids.dtype != torch.int64 or embeddings.device != vehicle_ids.device:
        raise CarTraceError("Vehicle IDs must be int64 on the same device as the features")
    if not embeddings.is_floating_point() or not bool(torch.isfinite(embeddings).all().item()):
        raise CarTraceError("Contrastive embeddings must be finite floating-point values")
    norms = torch.linalg.vector_norm(embeddings, dim=1)
    if not torch.allclose(norms, torch.ones_like(norms), rtol=1e-5, atol=1e-6):
        raise CarTraceError("Contrastive embeddings must have unit length")

    self_pairs = torch.eye(len(embeddings), dtype=torch.bool, device=embeddings.device)
    positives = (vehicle_ids[:, None] == vehicle_ids[None, :]) & ~self_pairs
    positives_count = positives.sum(dim=1)
    if bool((positives_count == 0).any().item()):
        raise CarTraceError("Every batch row needs a same-vehicle positive")
    logits = embeddings @ embeddings.T / temperature
    if not bool(torch.isfinite(logits).all().item()):
        raise CarTraceError("Contrastive logits are non-finite")
    log_partition = logits.masked_fill(self_pairs, -torch.inf).logsumexp(dim=1)
    positive_logits = logits.masked_fill(~positives, 0).sum(dim=1) / positives_count
    return (log_partition - positive_logits).mean()
