"""Match local track numbers using V2 appearance and elapsed seconds."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray

from nive.errors import CarTraceError
from nive.protocol import read_test_protocol
from nive.retrieval import FloatArray
from tools.rank1 import load_demo
from ui.video_assets import ASSETS, ROOT, WINDOWS, file_sha256, label_path

MIN_SECONDS = 20
MAX_SECONDS = 65
MIN_SIMILARITY = 0.75
MIN_GAP = 0.08


@dataclass(frozen=True)
class Match:
    candidate: int | None
    similarity: float | None
    gap: float | None
    reason: str

    @property
    def track(self) -> int | None:
        return self.candidate if self.reason == "matched" else None


@dataclass(frozen=True)
class VideoIndex:
    left: FloatArray
    right: FloatArray
    exits: NDArray[np.float64]
    arrivals: NDArray[np.float64]

    def candidates(self, track: int) -> NDArray[np.intp]:
        delay = self.arrivals - self.exits[track]
        return np.flatnonzero((delay >= MIN_SECONDS - 1e-8) & (delay <= MAX_SECONDS + 1e-8))

    def match(self, track: int) -> Match:
        ids = self.candidates(track)
        if not len(ids):
            return Match(None, None, None, "empty")
        scores = self.right[ids] @ self.left[track]
        order = np.argsort(-scores, kind="stable")
        top = float(scores[order[0]])
        gap = top - float(scores[order[1]]) if len(order) > 1 else None
        reason = "matched"
        if top < MIN_SIMILARITY:
            reason = "weak"
        elif gap is not None and gap < MIN_GAP:
            reason = "close"
        return Match(int(ids[order[0]]), top, gap, reason)


def load_index() -> tuple[dict[str, Any], VideoIndex]:
    metadata = json.loads((ASSETS / "tracks.json").read_text(encoding="utf-8"))
    project = load_demo(ROOT)
    if (
        metadata["checkpoint_sha256"] != project.checkpoint_id
        or metadata["protocol"]
        != read_test_protocol(ROOT / "configs/experiments/final.yaml").identity
        or metadata["labels_sha256"] != [file_sha256(label_path(cam)) for cam, _, _ in WINDOWS]
        or metadata["descriptors_sha256"] != file_sha256(ASSETS / "descriptors.npz")
        or [(c["camera"], c["start"], c["duration"]) for c in metadata["cameras"]] != list(WINDOWS)
    ):
        raise CarTraceError(
            "Video paketi V2 modeliyle veya kayıtlarla uyuşmuyor. player-v4 paketini yenile."
        )
    with np.load(ASSETS / "descriptors.npz", allow_pickle=False) as features:
        left, right = (features[f"camera_{camera['camera']}"] for camera in metadata["cameras"])
    source, destination = metadata["cameras"]
    for matrix, camera in zip((left, right), (source, destination), strict=True):
        if (
            matrix.shape != (len(camera["tracks"]), 512)
            or not len(matrix)
            or not np.isfinite(matrix).all()
            or not np.allclose(np.linalg.norm(matrix, axis=1), 1.0, atol=1e-5)
        ):
            raise CarTraceError("Video özellikleri kutu kayıtlarıyla eşleşmiyor.")
    fps = int(metadata["fps"])
    exits = np.array([source["start"] + max(map(int, track)) / fps for track in source["tracks"]])
    arrivals = np.array(
        [destination["start"] + min(map(int, track)) / fps for track in destination["tracks"]]
    )
    return metadata, VideoIndex(left, right, exits, arrivals)
