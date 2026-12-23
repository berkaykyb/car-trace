"""Import the two camera recordings and labels needed by the video demo."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile, ZipInfo

ASSETS = {
    ("imagesc001", "video.mp4"): "camera-01.mp4",
    ("imagesc002", "video.mp4"): "camera-02.mp4",
    ("imagesc001", "sct", "sct_gt.txt"): "camera-01-tracks.txt",
    ("imagesc002", "sct", "sct_gt.txt"): "camera-02-tracks.txt",
    ("multi_cam_ground_turth.txt",): "Multi_CAM_Ground_Turth.txt",
}


def import_assets(archive: Path, output: Path) -> None:
    """Stream the expected members to a new directory and publish it after ZIP CRC checks."""
    with ZipFile(archive) as source:
        members: dict[str, ZipInfo] = {}
        for entry in source.infolist():
            if entry.is_dir():
                continue
            parts = PurePosixPath(entry.filename.casefold()).parts
            for suffix, filename in ASSETS.items():
                if parts[-len(suffix) :] == suffix:
                    if filename in members or entry.file_size == 0:
                        raise ValueError(
                            f"ZIP içinde {filename} için tek ve dolu bir dosya bekleniyor."
                        )
                    members[filename] = entry

        missing = set(ASSETS.values()) - members.keys()
        if missing:
            raise ValueError(f"ZIP içinde eksik dosyalar: {', '.join(sorted(missing))}")
        if output.exists():
            raise FileExistsError(
                "data/demo/roundabouthd zaten var. Var olan demo dosyalarını kullan."
            )

        output.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=output.parent) as temporary:
            staged = Path(temporary) / output.name
            staged.mkdir()
            for filename, entry in members.items():
                print(f"ZIP açılıyor: {filename}", flush=True)
                with source.open(entry) as input_file, (staged / filename).open("xb") as target:
                    shutil.copyfileobj(input_file, target, length=1024 * 1024)
            staged.rename(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="publisher's RoundaboutHD.zip")
    args = parser.parse_args()
    output = Path("data/demo/roundabouthd")
    try:
        import_assets(args.archive, output)
    except (BadZipFile, OSError, ValueError) as exc:
        parser.exit(1, f"RoundaboutHD: {exc}\n")
    print(f"Demo girdileri hazır: {output.as_posix()}")


if __name__ == "__main__":
    main()
