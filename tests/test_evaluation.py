import pytest

from nive.errors import CarTraceError
from nive.evaluation import QueryRank, QueryTruth, compare_ranks, rank_query, summarize_ranks
from nive.retrieval import Candidate


def test_micro_macro_cmc_and_mrr_use_full_identity_ranks() -> None:
    rows = [
        QueryRank(QueryTruth("q1", 1, "N"), 1, 8),
        QueryRank(QueryTruth("q2", 1, "N"), 7, 8),
        QueryRank(QueryTruth("q3", 2, "S"), 1, 8),
    ]
    summary = summarize_ranks(rows, expected_keys=["q1", "q2", "q3"], cmc_ranks=7)

    assert summary.micro.rank1_hits == 2
    assert summary.micro.rank1 == pytest.approx(2 / 3)
    assert summary.micro.rank5 == pytest.approx(2 / 3)
    assert summary.micro.mrr == pytest.approx((1 + 1 / 7 + 1) / 3)
    assert summary.macro_rank1 == 0.75
    assert summary.by_view["N"].queries == 2
    assert summary.by_view["S"].rank1 == 1.0
    assert summary.cmc == pytest.approx([2 / 3] * 6 + [1])


def test_rejects_missing_duplicate_and_incomplete_query_results() -> None:
    truth = QueryTruth("q1", 2, "N")
    candidates = [Candidate(1, 1, "g1", "S", 0.5)]
    with pytest.raises(CarTraceError, match="No eligible correct candidate"):
        rank_query(truth, candidates)
    with pytest.raises(CarTraceError, match="Invalid candidate ranking"):
        rank_query(truth, [*candidates, Candidate(2, 1, "g2", "S", 0.4)])
    rows = [QueryRank(truth, 1, 5)]
    with pytest.raises(CarTraceError, match="expected query manifest"):
        summarize_ranks(rows, expected_keys=["q1", "q2"])
    with pytest.raises(CarTraceError, match="expected query manifest"):
        summarize_ranks(rows * 2, expected_keys=["q1"])


@pytest.mark.parametrize(("rank", "expected"), [(1, 1.0), (9, 0.0)])
def test_all_hits_and_all_misses(rank: int, expected: float) -> None:
    rows = [QueryRank(QueryTruth(f"q{i}", i, "N"), rank, 9) for i in range(3)]
    summary = summarize_ranks(rows, expected_keys=["q0", "q1", "q2"])
    assert summary.micro.rank1 == expected
    assert summary.micro.rank5 == expected
    assert summary.micro.mrr == pytest.approx(1 / rank)


def test_paired_comparison_keeps_queries_from_one_vehicle_together() -> None:
    truths = [QueryTruth(f"q{i}", vehicle, "N") for i, vehicle in enumerate([1, 1, 2, 3])]
    reference = [
        QueryRank(truth, rank, 9) for truth, rank in zip(truths, [2, 2, 1, 1], strict=True)
    ]
    candidate = [
        QueryRank(truth, rank, 9) for truth, rank in zip(truths, [1, 1, 2, 1], strict=True)
    ]
    stats = compare_ranks(reference, candidate, k=1, samples=1000, seed=7)
    assert (stats.both_hit, stats.reference_only, stats.candidate_only, stats.both_miss) == (
        1,
        1,
        2,
        0,
    )
    assert stats.delta == pytest.approx(0.25)
    assert stats.confidence_low < stats.delta < stats.confidence_high
    assert compare_ranks(reference[::-1], candidate[::-1], k=1, samples=1000, seed=7) == stats
    with pytest.raises(CarTraceError, match="identical unique query keys"):
        compare_ranks(reference, candidate[:-1], k=1)


def test_paired_bootstrap_never_splits_queries_inside_a_cluster() -> None:
    truths = [QueryTruth("q1", 17, "N"), QueryTruth("q2", 17, "EN")]
    left = [QueryRank(truths[0], 6, 9), QueryRank(truths[1], 1, 9)]
    right = [QueryRank(truths[0], 1, 9), QueryRank(truths[1], 6, 9)]
    stats = compare_ranks(left, right, k=5, samples=100, seed=10)
    assert stats.candidate_only == stats.reference_only == 1
    assert stats.confidence_low == stats.delta == stats.confidence_high == 0
