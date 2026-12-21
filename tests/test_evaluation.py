import pytest

from nive.errors import CarTraceError
from nive.evaluation import QueryRank, QueryTruth, rank_query, summarize_ranks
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
