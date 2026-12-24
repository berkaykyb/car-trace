"""Start the Car Trace two-camera video demo."""

from __future__ import annotations

import argparse

from nive.errors import CarTraceError
from ui.video_server import launch


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--video",
        action="store_true",
        help="kept for compatibility; the two-camera video demo is the default",
    )
    parser.add_argument("--port", type=int, default=7866, help="local server port (default: 7866)")
    parser.add_argument("--open", action="store_true", help="open the demo in the browser")
    args = parser.parse_args()
    try:
        launch(args.port, args.open)
    except (CarTraceError, OSError) as exc:
        parser.exit(1, f"Video demosu: {exc}\n")


if __name__ == "__main__":
    main()
