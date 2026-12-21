"""Identity-disjoint development splits built only from official training images."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass, replace

import numpy as np

from nive.data import ImageRecord, Split, catalog_sha256
from nive.errors import CarTraceError

DEVELOPMENT_PROTOCOL = "nive1303-development-cross-view-v1"


@dataclass(frozen=True, slots=True)
class DevelopmentSplit:
    fit: tuple[ImageRecord, ...]
    query: tuple[ImageRecord, ...]
    gallery: tuple[ImageRecord, ...]
    gallery_only_ids: tuple[int, ...]

    def manifest(self) -> dict[str, object]:
        return {
            role: {
                "rows": len(rows),
                "vehicles": len({row.vehicle_id for row in rows}),
                "keys_sha256": catalog_sha256(rows),
            }
            for role, rows in (("fit", self.fit), ("query", self.query), ("gallery", self.gallery))
        } | {"gallery_only_ids": list(self.gallery_only_ids)}


def _separate_views(
    records: Sequence[ImageRecord], rng: np.random.Generator
) -> tuple[list[ImageRecord], list[ImageRecord]]:
    by_code: dict[str, list[ImageRecord]] = defaultdict(list)
    for row in records:
        by_code[row.view_code].append(row)
    if len(by_code) < 2:
        return [], list(records)

    query: list[ImageRecord] = []
    gallery: list[ImageRecord] = []
    for code in sorted(by_code):
        ordered = sorted(by_code[code], key=lambda row: row.image_key)
        shuffled = [ordered[int(index)] for index in rng.permutation(len(ordered))]
        gallery.append(shuffled[0])
        if len(shuffled) > 1:
            query.append(shuffled[1])
            gallery.extend(shuffled[2:])
    if not query:
        query.append(gallery.pop(0))
    return query, gallery


def make_development_split(
    training: Sequence[ImageRecord], *, validation_ids: int = 140, seed: int = 42
) -> DevelopmentSplit:
    """Hold out complete identities and guarantee a different view for every query."""
    if not training or any(record.split is not Split.TRAIN for record in training):
        raise CarTraceError("Development splits may use only official training rows")
    if len({row.image_key for row in training}) != len(training):
        raise CarTraceError("Development image keys must be unique")
    if len({row.row_index for row in training}) != len(training) or any(
        row.row_index < 0 for row in training
    ):
        raise CarTraceError("Development rows must have distinct non-negative feature indices")
    if seed < 0:
        raise CarTraceError("Split seed must be non-negative")
    identities = sorted({row.vehicle_id for row in training})
    if not 1 <= validation_ids < len(identities):
        raise CarTraceError("Validation must hold out at least one and fewer than all identities")
    shuffled = np.random.default_rng(seed).permutation(identities)
    held_out = {int(identity) for identity in shuffled[:validation_ids]}
    fit = tuple(row for row in training if row.vehicle_id not in held_out)
    held_out_rows: dict[int, list[ImageRecord]] = defaultdict(list)
    for row in training:
        if row.vehicle_id in held_out:
            held_out_rows[row.vehicle_id].append(row)

    rng = np.random.default_rng(seed)
    query: list[ImageRecord] = []
    gallery: list[ImageRecord] = []
    gallery_only: list[int] = []
    for identity in sorted(held_out_rows):
        probes, matches = _separate_views(held_out_rows[identity], rng)
        query.extend(replace(row, split=Split.QUERY) for row in probes)
        gallery.extend(replace(row, split=Split.GALLERY) for row in matches)
        if not probes:
            gallery_only.append(identity)
    if not query:
        raise CarTraceError("Validation contains no identities with an eligible cross-view query")
    return DevelopmentSplit(fit, tuple(query), tuple(gallery), tuple(gallery_only))
