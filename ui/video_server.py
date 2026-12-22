"""Serve the recorded two-camera demo and rank camera 2 tracks with model C."""

from __future__ import annotations

import json
import webbrowser
from pathlib import Path
from threading import Timer

import numpy as np
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from nive.errors import CarTraceError
from nive.protocol import read_test_protocol
from ui.video_assets import ASSETS, CHECKPOINT, ROOT, file_sha256, prepare_assets

UI = Path(__file__).resolve().parent


def create_app() -> FastAPI:
    if not ASSETS.exists():
        prepare_assets()
    metadata = json.loads((ASSETS / "tracks.json").read_text(encoding="utf-8"))
    if (
        metadata["checkpoint_sha256"] != file_sha256(CHECKPOINT)
        or metadata["protocol"]
        != read_test_protocol(ROOT / "configs/experiments/final.yaml").identity
    ):
        raise CarTraceError("Video özellikleri ve nihai ağırlık farklı. Video paketini yenile.")
    with np.load(ASSETS / "descriptors.npz", allow_pickle=False) as features:
        left, right = (features[f"camera_{camera['camera']}"] for camera in metadata["cameras"])
    source, destination = metadata["cameras"]
    for matrix, camera in zip((left, right), (source, destination), strict=True):
        if (
            matrix.shape != (len(camera["tracks"]), 128)
            or not len(matrix)
            or not np.isfinite(matrix).all()
            or not np.allclose(np.linalg.norm(matrix, axis=1), 1.0, atol=1e-5)
        ):
            raise CarTraceError("Video özellikleri kutu kayıtlarıyla eşleşmiyor.")
    fps = int(metadata["fps"])
    exits = [source["start"] + max(map(int, track)) / fps for track in source["tracks"]]
    arrivals = np.array(
        [destination["start"] + min(map(int, track)) / fps for track in destination["tracks"]]
    )

    app = FastAPI()

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(
            UI / "video.html", media_type="text/html", headers={"Cache-Control": "no-cache"}
        )

    @app.get("/video.css")
    def stylesheet() -> FileResponse:
        return FileResponse(
            UI / "video.css", media_type="text/css", headers={"Cache-Control": "no-cache"}
        )

    @app.get("/video.js")
    def script() -> FileResponse:
        return FileResponse(
            UI / "video.js", media_type="text/javascript", headers={"Cache-Control": "no-cache"}
        )

    @app.get("/cameras/{camera}.mp4")
    def camera_video(camera: int) -> FileResponse:
        if camera not in (1, 2):
            raise HTTPException(status_code=404)
        return FileResponse(ASSETS / f"camera-{camera}.mp4", media_type="video/mp4")

    @app.get("/tracks")
    def tracks() -> dict[str, object]:
        return {
            "fps": fps,
            "example_time": metadata["example_time"],
            "cameras": metadata["cameras"],
        }

    @app.get("/match/{track}")
    def match(track: int) -> dict[str, int | float | None]:
        if not 0 <= track < len(left):
            raise HTTPException(status_code=404, detail="Sol videodaki araç izi bulunamadı.")
        candidates = np.flatnonzero((arrivals > exits[track]) & (arrivals <= exits[track] + 90))
        if not len(candidates):
            return {"track": None, "similarity": None, "arrival": None}
        scores = right[candidates] @ left[track]
        rank = int(np.argmax(scores))
        best = int(candidates[rank])
        return {"track": best, "similarity": float(scores[rank]), "arrival": float(arrivals[best])}

    return app


def launch(port: int, open_browser: bool) -> None:
    app = create_app()
    if open_browser:
        timer = Timer(1, webbrowser.open, args=(f"http://127.0.0.1:{port}",))
        timer.daemon = True
        timer.start()
    uvicorn.run(app, host="127.0.0.1", port=port, access_log=False)
