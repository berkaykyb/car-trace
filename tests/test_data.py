import hashlib
import json
from functools import partial
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile

import pytest
from PIL import Image

from nive import cli
from nive.cli import main
from nive.data import Split, SplitSize, catalog_sha256, open_nive_archive, validate_catalog
from nive.errors import CarTraceError

TRAIN = "NiVe1303/train/12/EN_a.jpg"
QUERY = "NiVe1303/test/query/31/N_query.jpg"
GALLERY = "NiVe1303/test/gallery/31/S_gallery.jpg"


def jpeg_bytes(size: tuple[int, int] = (256, 256)) -> bytes:
    stream = BytesIO()
    Image.new("RGB", size, color=(10, 20, 30)).save(stream, format="JPEG")
    return stream.getvalue()


def write_zip(path: Path, *, query: str = QUERY, gallery: str = GALLERY) -> None:
    with ZipFile(path, "w") as archive:
        for name in (TRAIN, query, gallery):
            archive.writestr(name, jpeg_bytes())
        archive.writestr("NiVe1303/train_MK_PURE/12/N_mask.png", b"excluded")


def test_inner_and_outer_archive_have_the_same_catalog(tmp_path: Path) -> None:
    inner = tmp_path / "inner.zip"
    write_zip(inner)
    outer = tmp_path / "outer.zip"
    with ZipFile(outer, "w") as archive:
        archive.write(inner, "NiVe1303/NiVe1303.zip")
    digest = hashlib.sha256(inner.read_bytes()).hexdigest()

    catalogs = []
    for path in (inner, outer):
        with open_nive_archive(path, expected_sha256=digest) as archive:
            rows = archive.catalog()
            catalogs.append(rows)
            assert archive.sha256 == digest
            assert len(rows) == 3
            assert rows[0].view_code == "EN"
            with archive.read_rgb(rows[0]) as image:
                assert image.mode == "RGB"
                assert image.size == (256, 256)
            report = validate_catalog(rows)
            assert report.splits[Split.TRAIN] == SplitSize(1, 1)
            assert report.gallery_ids_by_query_view["N"] == 1
            assert report.gallery_ids_by_query_view["S"] == 0
    assert catalogs[0] == catalogs[1]
    assert catalog_sha256(catalogs[0]) == catalog_sha256(catalogs[1])


def test_catalog_round_robin_and_partition_rows(tmp_path: Path) -> None:
    path = tmp_path / "inner.zip"
    write_zip(path)
    with ZipFile(path, "a") as archive:
        archive.writestr("NiVe1303/train/23/S_b.jpg", jpeg_bytes())
        archive.writestr("NiVe1303/train/12/N_c.jpg", jpeg_bytes())
    with open_nive_archive(path, expected_sha256=None) as archive:
        rows = archive.catalog(seed=8)
        assert [row.vehicle_id for row in rows[:3]] == [12, 23, 12]
        assert [row.row_index for row in rows] == [0, 1, 2, 0, 1]
        assert rows == archive.catalog(seed=8)


def test_gallery_upload_sidecars_leave_the_ordered_catalog_unchanged(tmp_path: Path) -> None:
    path = tmp_path / "inner.zip"
    write_zip(path)
    with open_nive_archive(path, expected_sha256=None) as archive:
        expected = archive.catalog()
        assert archive.upload_sidecar_count == 0
    with ZipFile(path, "a") as archive:
        archive.writestr(GALLERY + ".baiduyun.uploading.cfg", b"upload metadata")
    with open_nive_archive(path, expected_sha256=None) as archive:
        assert archive.catalog() == expected
        assert archive.upload_sidecar_count == 1


@pytest.mark.parametrize(
    "name", [GALLERY + ".cfg", GALLERY + "_missing.jpg.baiduyun.uploading.cfg"]
)
def test_rejects_unknown_or_unpaired_gallery_files(tmp_path: Path, name: str) -> None:
    path = tmp_path / "inner.zip"
    write_zip(path)
    with ZipFile(path, "a") as archive:
        archive.writestr(name, b"metadata")
    with open_nive_archive(path, expected_sha256=None) as archive:
        with pytest.raises(CarTraceError, match="Invalid image path"):
            archive.catalog()


@pytest.mark.parametrize(
    ("query", "gallery", "failure"),
    [
        (QUERY, "NiVe1303/test/gallery/31/N_same.jpg", "cross-view positive"),
        (QUERY, "NiVe1303/test/gallery/42/S_wrong.jpg", "identity sets differ"),
        (
            "NiVe1303/test/query/12/N_train.jpg",
            "NiVe1303/test/gallery/12/S_train.jpg",
            "identities overlap",
        ),
        ("NiVe1303/test/query/031/N_query.jpg", GALLERY, "Ambiguous numeric vehicle identity"),
        ("NiVe1303/test/query/31/NE_query.jpg", GALLERY, "Unknown image code"),
    ],
)
def test_rejects_invalid_catalogs(tmp_path: Path, query: str, gallery: str, failure: str) -> None:
    path = tmp_path / "inner.zip"
    write_zip(path, query=query, gallery=gallery)
    with open_nive_archive(path, expected_sha256=None) as archive:
        with pytest.raises(CarTraceError, match=failure):
            validate_catalog(archive.catalog())


def test_invalid_jpeg_dimensions_and_bad_crc_are_rejected(tmp_path: Path) -> None:
    path = tmp_path / "inner.zip"
    payload = jpeg_bytes((4, 4))
    with ZipFile(path, "w", compression=ZIP_STORED) as archive:
        archive.writestr(TRAIN, payload)
    with open_nive_archive(path, expected_sha256=None) as archive:
        with pytest.raises(CarTraceError, match="256×256"):
            archive.read_rgb(archive.catalog()[0])

    raw = bytearray(path.read_bytes())
    raw[raw.index(payload) + 4] ^= 1
    path.write_bytes(raw)
    with open_nive_archive(path, expected_sha256=None) as archive:
        with pytest.raises(CarTraceError, match="Cannot read JPEG"):
            archive.read_rgb(archive.catalog()[0])


def test_duplicate_member_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "inner.zip"
    with ZipFile(path, "w") as archive:
        archive.writestr(TRAIN, jpeg_bytes())
        with pytest.warns(UserWarning, match="Duplicate name"):
            archive.writestr(TRAIN, jpeg_bytes())
    with pytest.raises(CarTraceError, match="Duplicate ZIP member"):
        with open_nive_archive(path, expected_sha256=None):
            pass


def test_cli_fails_on_missing_or_unverified_archive(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "inner.zip"
    assert main(["validate-data", "--archive", str(path)]) == 1
    assert "Cannot open NiVe1303 ZIP" in capsys.readouterr().err
    write_zip(path)
    assert main(["validate-data", "--archive", str(path)]) == 1
    assert "SHA-256 mismatch" in capsys.readouterr().err


def test_cli_validates_and_decodes_a_trusted_fixture(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "gece görüntüleri.zip"
    write_zip(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    monkeypatch.setattr(
        cli, "open_nive_archive", partial(open_nive_archive, expected_sha256=digest)
    )
    monkeypatch.setattr(cli, "NIVE1303_SIZES", {split: SplitSize(1, 1) for split in Split})

    assert main(["validate-data", "--archive", str(path), "--decode"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["decoded_images"] == 3
    assert report["archive_sha256"] == digest
