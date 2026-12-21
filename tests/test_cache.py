import json
from collections.abc import Iterable, Iterator
from dataclasses import replace
from functools import partial
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest
from PIL import Image

from nive import cli, encoder
from nive.cache import assemble_features, read_feature_cache, save_feature_cache, select_partition
from nive.data import ImageRecord, Split, SplitSize, open_nive_archive
from nive.encoder import OSNET_SHA384, PREPROCESS_ID, EncoderProfile, FloatArray
from nive.errors import CarTraceError

PROFILE = EncoderProfile(OSNET_SHA384, PREPROCESS_ID, "test-runtime", "CPU", "f32", ("MVN",))
RECORDS = (
    ImageRecord("train/1/N_a.jpg", Split.TRAIN, 1, "N", 0),
    ImageRecord("test/query/3/N_b.jpg", Split.QUERY, 3, "N", 0),
    ImageRecord("test/gallery/3/S_c.jpg", Split.GALLERY, 3, "S", 1),
)


def test_assembles_out_of_order_results_and_checks_missing_duplicate_rows() -> None:
    records = select_partition(RECORDS, "test")
    first = np.full(512, 1, dtype=np.float32)
    second = np.full(512, 2, dtype=np.float32)
    np.testing.assert_array_equal(
        assemble_features(records, [(1, second), (0, first)]), np.stack([first, second])
    )
    with pytest.raises(CarTraceError, match="duplicate feature row"):
        assemble_features(records, [(1, second), (1, second)])
    with pytest.raises(CarTraceError, match="Feature rows missing"):
        assemble_features(records, [(1, second)])


def test_atomic_cache_roundtrip_rejects_stale_profile_and_corrupt_rows(tmp_path: Path) -> None:
    records = select_partition(RECORDS, "test")
    matrix = np.ones((2, 512), dtype=np.float32)
    path = tmp_path / "test.npz"
    original = save_feature_cache(
        path, matrix, records, archive_sha256="archive", partition="test", profile=PROFILE
    )
    restored = read_feature_cache(path, records, archive_sha256="archive", partition="test")
    assert original.names == restored.names
    assert original.manifest == restored.manifest
    assert list(tmp_path.iterdir()) == [path]
    np.testing.assert_array_equal(matrix, restored.features)

    with pytest.raises(CarTraceError, match="does not match archive"):
        read_feature_cache(path, records, archive_sha256="other", partition="test")
    with pytest.raises(CarTraceError, match="active inference profile"):
        read_feature_cache(
            path,
            records,
            archive_sha256="archive",
            partition="test",
            expected_profile=replace(PROFILE, openvino="changed"),
        )
    with pytest.raises(CarTraceError, match="already exists"):
        save_feature_cache(
            path, matrix, records, archive_sha256="archive", partition="test", profile=PROFILE
        )
    tampered = tmp_path / "tampered.npz"
    np.savez(
        tampered,
        X=matrix * 2,
        names=np.array(original.names),
        manifest=np.str_(json.dumps(original.manifest)),
    )
    with pytest.raises(CarTraceError, match="matrix digest mismatch"):
        read_feature_cache(tampered, records, archive_sha256="archive", partition="test")
    broken = tmp_path / "broken.npz"
    broken.write_bytes(path.read_bytes()[:80])
    with pytest.raises(CarTraceError, match="Cannot read feature cache"):
        read_feature_cache(broken, records, archive_sha256="archive", partition="test")


def test_cli_creates_and_reuses_cache_then_verifies_without_opening_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    archive = tmp_path / "synthetic.zip"
    image_bytes = BytesIO()
    Image.new("RGB", (256, 256)).save(image_bytes, "JPEG")
    with ZipFile(archive, "w") as bundle:
        for row in RECORDS:
            bundle.writestr(f"NiVe1303/{row.image_key}", image_bytes.getvalue())
    monkeypatch.setattr(cli, "open_nive_archive", partial(open_nive_archive, expected_sha256=None))
    monkeypatch.setattr(cli, "NIVE1303_SIZES", {split: SplitSize(1, 1) for split in Split})

    class FakeEncoder:
        calls = 0
        opens = 0
        profile = PROFILE

        def __init__(self, path: Path) -> None:
            FakeEncoder.opens += 1

        def encode(self, image: Image.Image, *, image_key: str) -> FloatArray:
            FakeEncoder.calls += 1
            return np.ones(512, dtype=np.float32)

        def encode_many(
            self, images: Iterable[tuple[int, str, Image.Image]], *, requests: int
        ) -> Iterator[tuple[int, FloatArray]]:
            for index, key, image in images:
                yield index, self.encode(image, image_key=key)

    monkeypatch.setattr(encoder, "OsnetEncoder", FakeEncoder)
    path = tmp_path / "features.npz"
    args = ["--archive", str(archive), "--partition", "test", "--cache", str(path)]
    for step, status in (
        ("extract-features", "created"),
        ("extract-features", "reused"),
        ("verify-features", "verified"),
    ):
        assert cli.main([step, *args]) == 0
        result = json.loads(capsys.readouterr().out)
        assert result["shape"] == [2, 512]
        assert result["status"] == status
    assert FakeEncoder.calls == 2
    assert FakeEncoder.opens == 2
