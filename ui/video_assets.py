"""Prepare the two-camera replay and model embeddings from local RoundaboutHD files."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from collections import defaultdict
from collections.abc import Iterator
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from nive.assessment import load_method
from nive.cache import read_feature_cache, select_partition
from nive.data import catalog_sha256, open_nive_archive
from nive.encoder import FloatArray, OsnetEncoder
from nive.errors import CarTraceError
from nive.protocol import read_test_protocol
from nive.retrieval import normalize_embeddings
from nive.transforms import fit_center

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data/demo/roundabouthd"
ASSETS = DATA / "player-v2"
CHECKPOINT = ROOT / "runs/final-seed-42/nive_mlp.pt"
LABELS = DATA / "Multi_CAM_Ground_Turth.txt"
FPS = 15
WIDTH, HEIGHT = 1280, 720
WINDOWS = ((1, 8, 14), (2, 44, 17))
Box = tuple[float, float, float, float]
Track = dict[int, Box]


def file_sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def load_tracks(camera: int, start: int, duration: int) -> list[Track]:
    # The published identity is only used to group boxes within this camera.
    tracks: dict[int, Track] = defaultdict(dict)
    with LABELS.open(encoding="utf-8-sig") as handle:
        for line in handle:
            fields = line.split()
            if not fields or int(fields[0]) != camera:
                continue
            frame = int(fields[2]) - 1 - start * FPS
            if not 0 <= frame < duration * FPS:
                continue
            x, y, width, height = map(float, fields[3:7])
            box = (
                max(x / 3840, 0.0),
                max(y / 2160, 0.0),
                min((x + width) / 3840, 1.0),
                min((y + height) / 2160, 1.0),
            )
            if box[2] > box[0] and box[3] > box[1]:
                tracks[int(fields[1])][frame] = box
    return sorted(tracks.values(), key=lambda track: (min(track), track[min(track)]))


def sample_crops(
    ffmpeg: str, video: Path, tracks: list[Track]
) -> Iterator[tuple[int, str, Image.Image]]:
    samples: dict[int, list[tuple[int, Box]]] = defaultdict(list)
    for track_id, track in enumerate(tracks):

        def area(frame: int) -> float:
            x, y, right, bottom = track[frame]
            return (right - x) * (bottom - y)

        eligible = sorted(track, key=area, reverse=True)
        chosen: list[int] = []
        for frame in eligible:
            if all(abs(frame - other) >= 6 for other in chosen):
                chosen.append(frame)
                samples[frame].append((track_id, track[frame]))
            if len(chosen) == 8:
                break
    size = WIDTH * HEIGHT * 3
    command = [
        ffmpeg,
        "-v",
        "error",
        "-i",
        str(video),
        "-an",
        "-pix_fmt",
        "rgb24",
        "-c:v",
        "rawvideo",
        "-threads",
        "1",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    with subprocess.Popen(command, stdout=subprocess.PIPE) as decoder:
        assert decoder.stdout is not None
        frame = 0
        while pixels := decoder.stdout.read(size):
            if len(pixels) != size:
                raise CarTraceError("Video decoder returned an incomplete frame")
            if frame in samples:
                image = Image.frombytes("RGB", (WIDTH, HEIGHT), pixels)
                for track_id, (x, y, right, bottom) in samples.pop(frame):
                    crop = image.crop(
                        (
                            int(x * WIDTH),
                            int(y * HEIGHT),
                            int(np.ceil(right * WIDTH)),
                            int(np.ceil(bottom * HEIGHT)),
                        )
                    )
                    yield track_id, f"{track_id}:{frame}", crop
            frame += 1
        if decoder.wait() != 0 or samples:
            raise CarTraceError("Video frames do not cover the annotated tracks")


def prepare_assets() -> None:
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        executables = ROOT / ".cache/roundabout-tools/imageio_ffmpeg/binaries"
        ffmpeg = next((str(path) for path in executables.glob("ffmpeg*.exe")), None)
    if ffmpeg is None:
        raise CarTraceError("FFmpeg gerekli. PATH'e ekleyip video demosunu yeniden aç.")
    protocol = read_test_protocol(ROOT / "configs/experiments/final.yaml")
    with open_nive_archive(ROOT / "data/raw/NiVe1303.zip") as archive:
        catalog = select_partition(archive.catalog(), "train")
        cache = read_feature_cache(
            ROOT / "artifacts/features/train.npz",
            catalog,
            archive_sha256=archive.sha256,
            partition="train",
        )
        feature_id = str(cache.manifest["features_sha256"])
        if (
            archive.sha256 != protocol.inputs["archive_sha256"]
            or feature_id != protocol.inputs["train_features_sha256"]
            or catalog_sha256(catalog) != protocol.inputs["fit_sha256"]
        ):
            raise CarTraceError("Eğitim verisi nihai protokolle eşleşmiyor.")
    encoder = OsnetEncoder(ROOT / "artifacts/models/osnet_ain_x1_0_vehicle_reid.onnx")
    center = fit_center(cache.features, catalog)
    project, space = load_method(
        center,
        feature_id=feature_id,
        method="C",
        checkpoint=CHECKPOINT,
        expected_step=protocol.projection_steps,
        linear=protocol.projection_linear,
        center_inputs=protocol.projection_center_inputs,
    )
    descriptors: dict[str, FloatArray] = {}
    metadata = []
    with TemporaryDirectory(dir=DATA) as workdir:
        staging = Path(workdir) / "player"
        staging.mkdir()
        for camera, start, duration in WINDOWS:
            tracks = load_tracks(camera, start, duration)
            if not tracks:
                raise CarTraceError(f"Kamera {camera} için kutu kaydı yok.")
            video = staging / f"camera-{camera}.mp4"
            subprocess.run(
                [
                    ffmpeg,
                    "-v",
                    "error",
                    "-ss",
                    str(start),
                    "-threads",
                    "3",
                    "-i",
                    str(DATA / f"camera-{camera:02}.mp4"),
                    "-t",
                    str(duration),
                    "-an",
                    "-vf",
                    f"scale={WIDTH}:{HEIGHT}",
                    "-c:v",
                    "libx264",
                    "-threads",
                    "3",
                    "-preset",
                    "veryfast",
                    "-pix_fmt",
                    "yuv420p",
                    "-movflags",
                    "+faststart",
                    str(video),
                ],
                check=True,
            )
            features: dict[int, list[FloatArray]] = defaultdict(list)
            for track, vector in encoder.encode_many(sample_crops(ffmpeg, video, tracks)):
                features[track].append(vector)
            means = [
                project(np.stack(features[index])).mean(axis=0) for index in range(len(tracks))
            ]
            descriptors[f"camera_{camera}"] = normalize_embeddings(np.stack(means))
            metadata.append({"start": start, "duration": duration, "tracks": tracks})
            print(f"Kamera {camera}: {len(tracks)} araç izi hazır.", flush=True)
        np.savez(
            staging / "descriptors.npz",
            camera_1=descriptors["camera_1"],
            camera_2=descriptors["camera_2"],
        )
        (staging / "tracks.json").write_text(
            json.dumps(
                {
                    "fps": FPS,
                    "cameras": metadata,
                    "protocol": protocol.identity,
                    "transform": space.transform_id,
                    "checkpoint_sha256": file_sha256(CHECKPOINT),
                    "labels_sha256": file_sha256(LABELS),
                },
                separators=(",", ":"),
            ),
            encoding="utf-8",
        )
        staging.rename(ASSETS)
