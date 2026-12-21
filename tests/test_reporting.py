import csv
import json
from dataclasses import replace
from pathlib import Path

import pytest

from nive.cli import main
from nive.errors import CarTraceError
from nive.evaluation import QueryTruth
from nive.reporting import RunMetadata, read_evaluation_run, write_evaluation_run
from nive.retrieval import Candidate

TRUTH = (QueryTruth("query/N_a.jpg", 7, "N"), QueryTruth("query/EN_b.jpg", 9, "EN"))
BASE = RunMetadata("base", "synthetic-v1", "gallery-v1", "A", "fixed-A")


def ranking(*ids: int) -> tuple[Candidate, ...]:
    return tuple(
        Candidate(rank, vehicle, f"gallery/{vehicle}.jpg", "S", 1.0 / rank)
        for rank, vehicle in enumerate(ids, 1)
    )


def write_sample(path: Path, spec: RunMetadata = BASE) -> None:
    write_evaluation_run(
        path,
        spec,
        TRUTH,
        dict(
            zip(
                (truth.image_key for truth in TRUTH),
                (ranking(7, 8, 9, 10, 11, 12), ranking(7, 8, 10, 11, 12, 9)),
                strict=True,
            )
        ),
    )


def test_csv_preserves_full_rank_and_only_exports_top_five_candidates(tmp_path: Path) -> None:
    path = tmp_path / BASE.run_id
    write_sample(path)
    with (path / "predictions.csv").open(newline="", encoding="utf-8") as handle:
        predictions = list(csv.DictReader(handle))
    assert len(predictions) == 10
    assert predictions[-1]["rank"] == "5"
    assert predictions[0]["method"] == "A"
    run = read_evaluation_run(path, expected_protocol=BASE.protocol_id)
    assert run.ranks[1].rank == 6
    assert run.ranks[1].candidate_count == 6
    assert run.metrics.micro.rank5 == 0.5
    assert run.metrics.micro.mrr == pytest.approx((1 + 1 / 6) / 2)
    assert json.loads((path / "metrics.json").read_text(encoding="utf-8"))["micro"]["rank5"] == 0.5

    (path / "metrics.json").write_text("{}", encoding="utf-8")
    assert read_evaluation_run(path).metrics == run.metrics
    with pytest.raises(FileExistsError):
        write_sample(path)


def test_rejects_modified_records_before_scoring(tmp_path: Path) -> None:
    path = tmp_path / BASE.run_id
    write_sample(path)
    with (path / "ranks.csv").open("a", encoding="utf-8") as handle:
        handle.write("added,7,N,1,5\n")
    with pytest.raises(CarTraceError, match="digest mismatch: ranks.csv"):
        read_evaluation_run(path)


def test_cli_recomputes_and_checks_identity_and_gallery(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    base = tmp_path / BASE.run_id
    candidate = tmp_path / "candidate"
    write_sample(base)
    write_sample(candidate, replace(BASE, run_id=candidate.name, method="C", transform_id="new-C"))
    assert main(["report-run", str(candidate), "--against", str(base), "--bootstrap", "20"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["comparison"]["rank1"]["delta"] == 0
    assert result["bootstrap"] == {"samples": 20, "seed": 42, "unit": "vehicle"}

    assert main(["report-run", str(base), "--protocol", "different"]) == 1
    assert "protocol does not match" in capsys.readouterr().err

    other_gallery = tmp_path / "other"
    write_sample(
        other_gallery, replace(BASE, run_id=other_gallery.name, gallery_id="other-gallery")
    )
    assert main(["report-run", str(base), "--against", str(other_gallery)]) == 1
    assert "different gallery manifests" in capsys.readouterr().err

    renamed = tmp_path / "renamed"
    base.rename(renamed)
    assert main(["report-run", str(renamed)]) == 1
    assert "manifest run ID" in capsys.readouterr().err
