"""Audit recorded handoffs after ranking, using shared labels only for scoring."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from typing import Any

from tools.rank1 import save_json
from ui.video_assets import DATA, file_sha256
from ui.video_matching import MAX_SECONDS, MIN_GAP, MIN_SECONDS, MIN_SIMILARITY, load_index

TRUTH = DATA / "Multi_CAM_Ground_Turth.txt"


def box_key(camera: int, frame: int, box: list[float]) -> tuple[int, ...]:
    return (camera, frame, *(round(x * 10) for x in box))


def identities(cameras: list[dict[str, Any]]) -> list[list[int | None]]:
    """Assign a shared ID only on a strict majority of matching frame/box tuples."""
    labels: dict[tuple[int, ...], int | None] = {}
    for line in TRUTH.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        cam, identity, frame, x, y, w, h, *_ = map(float, line.split())
        if cam in (1, 2):
            box = [max(0, x), max(0, y), min(3840, x + w), min(2160, y + h)]
            key = box_key(int(cam), int(frame) - 1, box)
            labels[key] = int(identity) if labels.get(key, identity) == identity else None
    result = []
    for camera in cameras:
        ids: list[int | None] = []
        for track in camera["tracks"]:
            votes: Counter[int | None] = Counter()
            for f, box in track.items():
                pixels = [v * scale for v, scale in zip(box, (3840, 2160, 3840, 2160), strict=True)]
                votes[labels.get(box_key(camera["camera"], int(f), pixels))] += 1
            top, n = votes.most_common(1)[0]
            ids.append(top if 2 * n > len(track) else None)
        result.append(ids)
    return result


def evaluate(output: Path) -> None:
    metadata, index = load_index()
    predictions = [index.match(i) for i in range(len(index.left))]
    left, right = identities(metadata["cameras"])
    end = metadata["cameras"][1]["duration"]
    rows = []
    for i, (identity, match) in enumerate(zip(left, predictions, strict=True)):
        t = float(index.exits[i])
        eligible = identity is not None and any(right[j] == identity for j in index.candidates(i))
        future = identity is not None and any(
            k == identity and arrival > t for k, arrival in zip(right, index.arrivals, strict=True)
        )
        top = match.candidate
        hit = eligible and top is not None and right[top] == identity
        shown = match.track is not None
        known = identity is not None and top is not None and right[top] is not None
        rows.append(
            dict(
                track=i,
                exit=t,
                **asdict(match),
                shown=shown,
                eligible=eligible,
                future=future,
                hit=hit,
                wrong=shown and known and not hit,
                unknown=shown and not known,
            )
        )

    def summarize(group: list[dict[str, Any]]) -> dict[str, int]:
        return dict(
            tracks=len(group),
            forward_pairs=sum(r["future"] for r in group),
            eligible=sum(r["eligible"] for r in group),
            rank1=sum(r["hit"] for r in group),
            shown=sum(r["shown"] for r in group),
            correct=sum(r["shown"] and r["hit"] for r in group),
            wrong=sum(r["wrong"] for r in group),
            unknown=sum(r["unknown"] for r in group),
            rejected_pairs=sum(r["eligible"] and not r["shown"] for r in group),
        )

    summary = {
        "first_half": summarize([r for r in rows if r["exit"] < end / 2]),
        "second_half": summarize([r for r in rows if r["exit"] >= end / 2]),
        "all": summarize(rows),
    }
    output.mkdir(parents=True, exist_ok=False)
    save_json(output / "predictions.json", rows)
    save_json(
        output / "summary.json",
        dict(
            summary=summary,
            ground_truth_sha256=file_sha256(TRUTH),
            checkpoint=metadata["checkpoint_sha256"],
            descriptors=metadata["descriptors_sha256"],
            seconds=[MIN_SECONDS, MAX_SECONDS],
            similarity=MIN_SIMILARITY,
            gap=MIN_GAP,
            mapped=[sum(v is not None for v in ids) for ids in (left, right)],
        ),
    )
    print(summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    evaluate(parser.parse_args().output)
