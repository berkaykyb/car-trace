"""Read and validate the version 1 NiVe1303 image archive."""

from __future__ import annotations

import hashlib
import re
from collections import Counter, deque
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass, replace
from enum import StrEnum
from io import BytesIO
from pathlib import Path
from tempfile import SpooledTemporaryFile
from typing import IO
from zipfile import BadZipFile, ZipFile, ZipInfo

import numpy as np
from PIL import Image

from nive.errors import CarTraceError

NIVE1303_SHA256 = "98b98075cff50055a7577d64633eeb6f21678deba12e79d6bf198c73a507c954"
VIEW_CODES = frozenset({"N", "S", "EN", "ES"})
CATALOG_ORDER = "split-archive-order-round-robin-v1"
_INNER_ARCHIVE = "NiVe1303/NiVe1303.zip"
_IMAGE_DIMENSIONS = (256, 256)
_MAX_ARCHIVE_BYTES = 768 * 1024 * 1024
_MAX_IMAGE_BYTES = 2 * 1024 * 1024
_MAX_MEMBERS = 200_000
_COPY_BLOCK = 1024 * 1024
_IMAGE_PATH = re.compile(r"NiVe1303/(train|test/query|test/gallery)/([0-9]{1,9})/([^/]+)")
_IMAGE_ROOTS = ("NiVe1303/train/", "NiVe1303/test/query/", "NiVe1303/test/gallery/")
_UPLOAD_SIDECAR_SUFFIX = ".baiduyun.uploading.cfg"


class Split(StrEnum):
    TRAIN = "train"
    QUERY = "query"
    GALLERY = "gallery"


@dataclass(frozen=True, slots=True)
class ImageRecord:
    image_key: str
    split: Split
    vehicle_id: int
    view_code: str
    row_index: int


@dataclass(frozen=True, slots=True)
class SplitSize:
    images: int
    identities: int


NIVE1303_SIZES = {
    Split.TRAIN: SplitSize(17_070, 703),
    Split.QUERY: SplitSize(2_887, 600),
    Split.GALLERY: SplitSize(11_778, 600),
}


@dataclass(frozen=True, slots=True)
class DatasetReport:
    splits: dict[Split, SplitSize]
    queries_per_view: dict[str, int]
    gallery_ids_by_query_view: dict[str, int]
    missing_positive_count: int


def _members(archive: ZipFile) -> dict[str, ZipInfo]:
    entries = archive.infolist()
    if len(entries) > _MAX_MEMBERS:
        raise CarTraceError("ZIP exceeds the member limit")

    result: dict[str, ZipInfo] = {}
    seen: set[str] = set()
    for entry in entries:
        name = entry.orig_filename
        key = name.removesuffix("/")
        parts = key.split("/")
        if (
            not name
            or any(part in {"", ".", ".."} for part in parts)
            or any(ord(char) < 32 or char in "\\:" for char in name)
        ):
            raise CarTraceError(f"Unsafe ZIP member: {name!r}")
        if key in seen:
            raise CarTraceError(f"Duplicate ZIP member: {key!r}")
        seen.add(key)
        if not entry.is_dir():
            result[key] = entry
    return result


def _check_size(entry: ZipInfo, limit: int) -> None:
    if not 0 < entry.file_size <= limit:
        raise CarTraceError(f"Invalid ZIP member size: {entry.filename!r}")


@dataclass(slots=True)
class NiveArchive:
    archive: ZipFile
    members: dict[str, ZipInfo]
    sha256: str

    def _is_upload_sidecar(self, name: str) -> bool:
        return (
            name.startswith("NiVe1303/test/gallery/")
            and name.endswith(".jpg" + _UPLOAD_SIDECAR_SUFFIX)
            and name.removesuffix(_UPLOAD_SIDECAR_SUFFIX) in self.members
        )

    @property
    def upload_sidecar_count(self) -> int:
        return sum(self._is_upload_sidecar(name) for name in self.members)

    def catalog(self, *, seed: int = 42) -> tuple[ImageRecord, ...]:
        groups: dict[tuple[Split, int], list[ImageRecord]] = {}
        identity_labels: dict[int, str] = {}
        for name, entry in self.members.items():
            if not name.startswith(_IMAGE_ROOTS) or self._is_upload_sidecar(name):
                continue
            match = _IMAGE_PATH.fullmatch(name)
            if match is None or not name.lower().endswith((".jpg", ".jpeg")):
                raise CarTraceError(f"Invalid image path: {name!r}")
            split = Split(match[1].split("/")[-1])
            identity_label = match[2]
            vehicle_id = int(identity_label)
            if identity_labels.setdefault(vehicle_id, identity_label) != identity_label:
                raise CarTraceError(f"Ambiguous numeric vehicle identity: {name!r}")
            view_code, separator, remainder = match[3].partition("_")
            if not separator or not remainder or view_code not in VIEW_CODES:
                raise CarTraceError(f"Unknown image code: {name!r}")
            _check_size(entry, _MAX_IMAGE_BYTES)
            groups.setdefault((split, vehicle_id), []).append(
                ImageRecord(name, split, vehicle_id, view_code, -1)
            )

        ordered: list[ImageRecord] = []
        for partition in ({Split.TRAIN}, {Split.QUERY, Split.GALLERY}):
            rng = np.random.default_rng(seed)
            queue: deque[Iterator[ImageRecord]] = deque()
            for (split, _), records in groups.items():
                if split in partition:
                    order = rng.permutation(len(records)).tolist()
                    queue.append(iter([records[index] for index in order]))
            row = 0
            while queue:
                group = queue.popleft()
                if (record := next(group, None)) is not None:
                    ordered.append(replace(record, row_index=row))
                    row += 1
                    queue.append(group)
        return tuple(ordered)

    def read_rgb(self, record: ImageRecord) -> Image.Image:
        try:
            entry = self.members[record.image_key]
            _check_size(entry, _MAX_IMAGE_BYTES)
            with self.archive.open(entry) as member:
                payload = member.read(_MAX_IMAGE_BYTES + 1)
            if len(payload) != entry.file_size:
                raise CarTraceError(f"Incorrect decoded ZIP size: {record.image_key!r}")
            with Image.open(BytesIO(payload), formats=["JPEG"]) as image:
                if image.size != _IMAGE_DIMENSIONS:
                    raise CarTraceError(f"Expected a 256×256 JPEG: {record.image_key!r}")
                return image.convert("RGB")
        except (KeyError, BadZipFile, OSError, RuntimeError, Image.DecompressionBombError) as exc:
            raise CarTraceError(f"Cannot read JPEG: {record.image_key!r}") from exc


@contextmanager
def open_nive_archive(
    path: Path, *, expected_sha256: str | None = NIVE1303_SHA256
) -> Iterator[NiveArchive]:
    """Accept an inner ZIP or the publisher's outer ZIP without expanding images to disk."""
    with ExitStack() as resources:
        try:
            source = resources.enter_context(path.open("rb"))
            if path.stat().st_size > _MAX_ARCHIVE_BYTES:
                raise CarTraceError("NiVe1303 ZIP exceeds the archive size limit")
            outer = resources.enter_context(ZipFile(source))
            outer_members = _members(outer)
            inner_entry = outer_members.get(_INNER_ARCHIVE)
            if inner_entry is None:
                source.seek(0)
                digest = hashlib.file_digest(source, "sha256").hexdigest()
                archive = outer
                members = outer_members
            else:
                _check_size(inner_entry, _MAX_ARCHIVE_BYTES)
                inner = resources.enter_context(
                    SpooledTemporaryFile[bytes](max_size=16 * _COPY_BLOCK, mode="w+b")
                )
                with outer.open(inner_entry) as zipped:
                    digest = _copy_inner(zipped, inner)
                inner.seek(0)
                archive = resources.enter_context(ZipFile(inner))
                members = _members(archive)
            _check_digest(digest, expected_sha256)
        except (BadZipFile, OSError, NotImplementedError) as exc:
            raise CarTraceError("Cannot open NiVe1303 ZIP") from exc
        yield NiveArchive(archive, members, digest)


def _copy_inner(source: IO[bytes], destination: SpooledTemporaryFile[bytes]) -> str:
    digest = hashlib.sha256()
    total = 0
    while block := source.read(_COPY_BLOCK):
        total += len(block)
        if total > _MAX_ARCHIVE_BYTES:
            raise CarTraceError("Inner NiVe1303 ZIP exceeds the archive size limit")
        digest.update(block)
        destination.write(block)
    return digest.hexdigest()


def _check_digest(actual: str, expected: str | None) -> None:
    if expected is not None and actual != expected:
        raise CarTraceError(f"NiVe1303 inner ZIP SHA-256 mismatch: {actual}")


def catalog_sha256(records: tuple[ImageRecord, ...]) -> str:
    digest = hashlib.sha256()
    for row in records:
        digest.update(row.image_key.encode("utf-8") + b"\n")
    return digest.hexdigest()


def validate_catalog(
    records: tuple[ImageRecord, ...], *, expected_sizes: dict[Split, SplitSize] | None = None
) -> DatasetReport:
    counts = Counter(record.split for record in records)
    identities: dict[Split, set[int]] = {split: set() for split in Split}
    gallery_views: dict[int, set[str]] = {}
    queries: list[ImageRecord] = []
    for record in records:
        identities[record.split].add(record.vehicle_id)
        if record.split is Split.GALLERY:
            gallery_views.setdefault(record.vehicle_id, set()).add(record.view_code)
        if record.split is Split.QUERY:
            queries.append(record)

    sizes = {split: SplitSize(counts[split], len(identities[split])) for split in Split}
    if expected_sizes is not None and sizes != expected_sizes:
        raise CarTraceError(f"Unexpected split sizes: got {sizes}, expected {expected_sizes}")
    if not all(counts.values()) or len(counts) != len(Split):
        raise CarTraceError("The catalog must contain train, query, and gallery rows")
    if identities[Split.TRAIN] & (identities[Split.QUERY] | identities[Split.GALLERY]):
        raise CarTraceError("Train and test vehicle identities overlap")
    if identities[Split.QUERY] != identities[Split.GALLERY]:
        raise CarTraceError("Query and gallery identity sets differ")

    missing = [
        row.image_key
        for row in queries
        if not gallery_views.get(row.vehicle_id, set()) - {row.view_code}
    ]
    if missing:
        raise CarTraceError(f"{len(missing)} queries lack a cross-view positive: {missing[0]!r}")
    candidates = {
        code: sum(bool(views - {code}) for views in gallery_views.values())
        for code in sorted(VIEW_CODES)
    }
    return DatasetReport(sizes, dict(Counter(q.view_code for q in queries)), candidates, 0)
