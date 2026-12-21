"""Evaluate complete identity rankings after retrieval has finished."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Collection, Iterable, Sequence
from dataclasses import dataclass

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
