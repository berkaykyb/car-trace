import numpy as np
import pytest

from ui.video_assets import sample_frames
from ui.video_matching import VideoIndex


def test_track_sampling_keeps_separated_clear_views() -> None:
    track = {i: (0.1, 0.2, 0.7, 0.8) for i in range(1, 81)}
    track[0] = (0.0, 0.1, 0.4, 0.4)
    track[81] = (0.3, 0.3, 0.31, 0.31)
    frames = sample_frames(track)
    assert len(set(frames)) == 8
    assert frames[0] == 1 and frames[-1] >= 71 and 81 not in frames
    assert sample_frames({1: track[0]}) == [1]


@pytest.mark.parametrize(
    ("arrivals", "scores", "reason", "expected"),
    [
        ([29.99, 30, 75, 75.01], [1.0, 0.77, 0.91, 1.0], "matched", 2),
        ([29, 76], [1.0, 1.0], "empty", None),
        ([30], [0.5], "weak", None),
        ([30, 31], [0.96, 0.93], "close", None),
        ([75], [0.90], "matched", 0),
    ],
)
def test_time_and_ambiguity_gate(
    arrivals: list[float], scores: list[float], reason: str, expected: int | None
) -> None:
    right = np.array([[s, (1 - s * s) ** 0.5] for s in scores], dtype=np.float32)
    index = VideoIndex(
        np.array([[1, 0]], dtype=np.float32), right, np.array([10.0]), np.array(arrivals)
    )
    match = index.match(0)
    assert match.track == expected and match.reason == reason
