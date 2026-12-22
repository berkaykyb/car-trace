import json
from dataclasses import asdict
from functools import partial
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest
import yaml

from nive import cli
from nive.cache import save_feature_cache, select_partition
from nive.checkpoint import save_projection
from nive.data import Split, SplitSize, catalog_sha256, open_nive_archive
from nive.encoder import OSNET_SHA384, PREPROCESS_ID, EncoderProfile
from nive.model import ProjectionHead
from nive.protocol import FINAL_PROTOCOL
from nive.reporting import read_evaluation_run
from nive.transforms import fit_center


def test_locked_test_assessment_rejects_unapproved_inputs_and_checks_all_methods(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    archive_path = tmp_path / "synthetic.zip"
    with ZipFile(archive_path, "w") as archive:
        for identity in range(4):
            for view in ("EN", "S"):
                archive.writestr(f"NiVe1303/train/{identity}/{view}_fit.jpg", b"catalog fixture")
        for identity in (100, 101):
            archive.writestr(f"NiVe1303/test/query/{identity}/EN_query.jpg", b"catalog fixture")
            archive.writestr(f"NiVe1303/test/gallery/{identity}/S_gallery.jpg", b"catalog fixture")
            archive.writestr(f"NiVe1303/test/gallery/{identity}/EN_extra.jpg", b"catalog fixture")
    with open_nive_archive(archive_path, expected_sha256=None) as archive:
        rows = archive.catalog()
        archive_id = archive.sha256
    train = select_partition(rows, "train")
    test = select_partition(rows, "test")
    queries = tuple(row for row in test if row.split is Split.QUERY)
    gallery = tuple(row for row in test if row.split is Split.GALLERY)
    rng = np.random.default_rng(80)
    train_features = rng.normal(size=(len(train), 512)).astype(np.float32)
    test_features = rng.normal(size=(len(test), 512)).astype(np.float32)
    train_path, test_path = tmp_path / "train.npz", tmp_path / "test.npz"
    profile = EncoderProfile(OSNET_SHA384, PREPROCESS_ID, "test-runtime", "CPU", "f32", ("MVN",))
    train_cache = save_feature_cache(
        train_path,
        train_features,
        train,
        archive_sha256=archive_id,
        partition="train",
        profile=profile,
    )
    feature_id = str(train_cache.manifest["features_sha256"])
    checkpoint = tmp_path / "projection.pt"
    save_projection(
        checkpoint,
        ProjectionHead(),
        fit_center(train_features, train),
        feature_id=feature_id,
        center_inputs=True,
        step=3,
    )
    monkeypatch.setattr(
        cli, "open_nive_archive", partial(open_nive_archive, expected_sha256=archive_id)
    )
    monkeypatch.setattr(
        cli,
        "NIVE1303_SIZES",
        {
            Split.TRAIN: SplitSize(8, 4),
            Split.QUERY: SplitSize(2, 2),
            Split.GALLERY: SplitSize(4, 2),
        },
    )
    core = [
        "evaluate",
        "--partition",
        "test",
        "--archive",
        str(archive_path),
        "--train-cache",
        str(train_path),
        "--test-cache",
        str(test_path),
    ]
    probe = [*core, "--method", "A", "--query-key", queries[0].image_key]
    assert cli.main(probe) == 1
    assert "requires --protocol-lock" in capsys.readouterr().err
    lock_path = tmp_path / "final.yaml"
    lock_args = ["--protocol-lock", str(lock_path)]
    lock_path.write_text("evaluation: [", encoding="utf-8")
    assert cli.main([*probe, *lock_args]) == 1
    assert "Cannot read final protocol lock" in capsys.readouterr().err
    inputs = {
        "archive_sha256": archive_id,
        "train_features_sha256": feature_id,
        "fit_sha256": catalog_sha256(train),
        "query_sha256": catalog_sha256(queries),
        "gallery_sha256": catalog_sha256(gallery),
    }
    lock = {
        "schema_version": 1,
        "protocol_id": FINAL_PROTOCOL,
        "evaluation": dict(inputs, gallery_sha256="0" * 64),
        "projection": {"steps": 3, "linear": False, "center_inputs": True},
    }
    lock_path.write_text(yaml.safe_dump(lock), encoding="utf-8")
    assert cli.main([*probe, *lock_args]) == 1
    assert "gallery_sha256 mismatch" in capsys.readouterr().err
    assert not test_path.exists()

    lock["evaluation"] = inputs
    lock_path.write_text(yaml.safe_dump(lock), encoding="utf-8")
    save_feature_cache(
        test_path, test_features, test, archive_sha256=archive_id, partition="test", profile=profile
    )
    summaries = []
    for method in "ABC":
        destination = tmp_path / f"locked-{method}"
        command = [*core, *lock_args, "--method", method]
        if method == "C":
            command.extend(["--checkpoint", str(checkpoint)])
        assert cli.main([*command, "--output", str(destination)]) == 0
        result = json.loads(capsys.readouterr().out)
        run = read_evaluation_run(destination, expected_protocol=result["protocol_id"])
        summaries.append(run.metadata.protocol_id)
        assert result["metrics"] == json.loads(json.dumps(asdict(run.metrics)))
        assert len(run.ranks) == 2 and all(row.candidate_count == 2 for row in run.ranks)
        assert cli.main([*command, "--query-key", queries[0].image_key]) == 0
        single = json.loads(capsys.readouterr().out)
        assert "metrics" not in single
        assert {row["view_code"] for row in single["candidates"]} == {"S"}
        assert len({row["vehicle_id"] for row in single["candidates"]}) == 2
    assert len(set(summaries)) == 1 and summaries[0].startswith(f"{FINAL_PROTOCOL}:")

    lock["projection"] = {"steps": 4, "linear": False, "center_inputs": True}
    lock_path.write_text(yaml.safe_dump(lock), encoding="utf-8")
    invalid = tmp_path / "wrong-step"
    assert (
        cli.main(
            [
                *core,
                *lock_args,
                "--method",
                "C",
                "--checkpoint",
                str(checkpoint),
                "--output",
                str(invalid),
            ]
        )
        == 1
    )
    assert "expects checkpoint step 4, got 3" in capsys.readouterr().err
    assert not invalid.exists()
