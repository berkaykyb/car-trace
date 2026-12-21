"""Evaluate complete identity rankings after retrieval has finished."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Collection, Iterable, Sequence
from dataclasses import dataclass

import numpy as np

from nive.errors import CarTraceError
from nive.retrieval import Candidate


@dataclass(frozen=True, slots=True)
class QueryTruth:
    image_key: str
    vehicle_id: int
    view_code: str


@dataclass(frozen=True, slots=True)
class QueryRank:
    truth: QueryTruth
    rank: int
    candidate_count: int


@dataclass(frozen=True, slots=True)
class RankSummary:
    queries: int
    rank1_hits: int
    rank5_hits: int
    rank1: float
    rank5: float
    mrr: float


@dataclass(frozen=True, slots=True)
class Evaluation:
    micro: RankSummary
    macro_rank1: float
    macro_rank5: float
    by_view: dict[str, RankSummary]
    cmc: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class PairedRank:
    k: int
    both_hit: int
    reference_only: int
    candidate_only: int
    both_miss: int
    delta: float
    confidence_low: float
    confidence_high: float


def rank_query(truth: QueryTruth, full_ranking: Sequence[Candidate]) -> QueryRank:
    """Attach the ground truth to one finished ranking."""
    identities: set[int] = set()
    correct_rank = 0
    for position, candidate in enumerate(full_ranking, 1):
        if position != candidate.rank or candidate.vehicle_id in identities:
            raise CarTraceError(f"Invalid candidate ranking for {truth.image_key!r}")
        identities.add(candidate.vehicle_id)
        if candidate.vehicle_id == truth.vehicle_id:
            correct_rank = position
    if correct_rank == 0:
        raise CarTraceError(f"No eligible correct candidate for {truth.image_key!r}")
    return QueryRank(truth, correct_rank, len(full_ranking))


def _summary(rows: Sequence[QueryRank]) -> RankSummary:
    count = len(rows)
    rank1 = sum(row.rank == 1 for row in rows)
    rank5 = sum(row.rank <= 5 for row in rows)
    return RankSummary(
        count, rank1, rank5, rank1 / count, rank5 / count, sum(1 / row.rank for row in rows) / count
    )


def summarize_ranks(
    ranks: Iterable[QueryRank], *, expected_keys: Collection[str], cmc_ranks: int = 5
) -> Evaluation:
    rows = tuple(ranks)
    if not rows or cmc_ranks < 1:
        raise CarTraceError("Evaluation needs queries and a positive CMC length")
    keys = {row.truth.image_key for row in rows}
    expected = set(expected_keys)
    if len(keys) != len(rows) or len(expected) != len(expected_keys) or keys != expected:
        raise CarTraceError("Ranked queries do not match the unique expected query manifest")
    if any(not 1 <= row.rank <= row.candidate_count for row in rows):
        raise CarTraceError("Query ranks must be within the full candidate list")

    by_view: dict[str, list[QueryRank]] = defaultdict(list)
    by_identity: dict[int, list[QueryRank]] = defaultdict(list)
    for row in rows:
        by_view[row.truth.view_code].append(row)
        by_identity[row.truth.vehicle_id].append(row)
    identity_summaries = [_summary(group) for group in by_identity.values()]
    return Evaluation(
        _summary(rows),
        sum(summary.rank1 for summary in identity_summaries) / len(identity_summaries),
        sum(summary.rank5 for summary in identity_summaries) / len(identity_summaries),
        {code: _summary(group) for code, group in sorted(by_view.items())},
        tuple(
            sum(row.rank <= threshold for row in rows) / len(rows)
            for threshold in range(1, cmc_ranks + 1)
        ),
    )


def compare_ranks(
    reference: Sequence[QueryRank],
    candidate: Sequence[QueryRank],
    *,
    k: int,
    samples: int = 2000,
    seed: int = 42,
) -> PairedRank:
    """Measure candidate minus reference with a paired vehicle-cluster bootstrap."""
    if k < 1 or samples < 1 or seed < 0 or not reference:
        raise CarTraceError(
            "Paired comparison needs queries, positive k and samples, and a valid seed"
        )
    reference_keys = {row.truth.image_key for row in reference}
    candidate_by_key = {row.truth.image_key: row for row in candidate}
    if (
        len(reference_keys) != len(reference)
        or len(candidate_by_key) != len(candidate)
        or reference_keys != candidate_by_key.keys()
    ):
        raise CarTraceError("Paired comparison needs identical unique query keys")

    clusters: dict[int, list[int]] = defaultdict(list)
    transitions = [0, 0, 0, 0]
    for old in reference:
        new = candidate_by_key[old.truth.image_key]
        if old.truth != new.truth or old.candidate_count != new.candidate_count:
            raise CarTraceError(f"Paired query metadata differs for {old.truth.image_key!r}")
        if not (1 <= old.rank <= old.candidate_count and 1 <= new.rank <= new.candidate_count):
            raise CarTraceError("Paired comparison needs valid full candidate ranks")
        hit_old, hit_new = old.rank <= k, new.rank <= k
        transitions[2 * int(hit_old) + int(hit_new)] += 1
        clusters[old.truth.vehicle_id].append(int(hit_new) - int(hit_old))

    ordered = [clusters[vehicle] for vehicle in sorted(clusters)]
    net = np.array([sum(group) for group in ordered], dtype=np.int64)
    counts = np.array([len(group) for group in ordered], dtype=np.int64)
    sampled_deltas = np.empty(samples, dtype=np.float64)
    generator = np.random.default_rng(seed)
    for start in range(0, samples, 256):
        end = min(start + 256, samples)
        selected = generator.integers(0, len(ordered), size=(end - start, len(ordered)))
        sampled_deltas[start:end] = net[selected].sum(axis=1) / counts[selected].sum(axis=1)
    low, high = np.quantile(sampled_deltas, [0.025, 0.975])
    both_miss, candidate_only, reference_only, both_hit = transitions
    return PairedRank(
        k,
        both_hit,
        reference_only,
        candidate_only,
        both_miss,
        (candidate_only - reference_only) / len(reference),
        float(low),
        float(high),
    )
