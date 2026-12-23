"""Serve the recorded two-camera demo and rank camera 2 tracks with model C."""

from __future__ import annotations

import webbrowser
from pathlib import Path
from threading import Timer

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from ui.video_assets import ASSETS, prepare_assets
from ui.video_matching import load_index

UI = Path(__file__).resolve().parent


def create_app() -> FastAPI:
    if not ASSETS.exists():
        prepare_assets()
    metadata, index_data = load_index()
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
            "fps": metadata["fps"],
            "example_time": metadata["example_time"],
            "cameras": metadata["cameras"],
        }

    @app.get("/match/{track}")
    def match(track: int) -> dict[str, str | int | float | None]:
        if not 0 <= track < len(index_data.left):
            raise HTTPException(status_code=404, detail="Sol videodaki araç izi bulunamadı.")
        result = index_data.match(track)
        best = result.track
        return {
            "track": best,
            "similarity": result.similarity,
            "reason": result.reason,
            "arrival": float(index_data.arrivals[best]) if best is not None else None,
        }

    return app


def launch(port: int, open_browser: bool) -> None:
    app = create_app()
    if open_browser:
        timer = Timer(1, webbrowser.open, args=(f"http://127.0.0.1:{port}",))
        timer.daemon = True
        timer.start()
    uvicorn.run(app, host="127.0.0.1", port=port, access_log=False)
