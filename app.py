"""Launch the development catalog on the loopback interface."""

from __future__ import annotations

import argparse
from contextlib import ExitStack
from pathlib import Path

from nive.data import open_nive_archive
from nive.demo import DemoCatalog
from nive.errors import CarTraceError

ASSETS = Path(__file__).resolve().parent / "tools" / "demo"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--train-cache", type=Path)
    parser.add_argument("--run", type=Path)
    parser.add_argument("--port", type=int, default=7860)
    args = parser.parse_args()
    sources = (args.archive, args.train_cache, args.run)
    if any(sources) and not all(sources):
        parser.error("--archive, --train-cache ve --run birlikte verilmeli")

    try:
        import gradio as gr
    except ModuleNotFoundError:
        parser.exit(1, "Demo bağımlılıkları için uv sync --locked --extra demo çalıştır.\n")

    with ExitStack() as stack:
        catalog = None
        message = "Kataloğu açmak için arşiv, eğitim önbelleği ve doğrulama koşusu gerekli."
        if all(sources):
            try:
                archive = stack.enter_context(open_nive_archive(args.archive))
                catalog = DemoCatalog.load(archive, args.train_cache, args.run)
            except (CarTraceError, OSError):
                message = (
                    "Katalog açılamadı. Arşiv, eğitim önbelleği ve koşu ağırlıklarını kontrol et."
                )

        with gr.Blocks(title="Car Trace", analytics_enabled=False) as demo:
            if catalog is None:
                gr.Markdown(f"# Car Trace\n\n{message}")
            else:
                source = catalog

                def lookup(position: int) -> dict[str, str]:
                    return source.lookup(position)

                gr.HTML(
                    html_template=(ASSETS / "catalog.html").read_text(encoding="utf-8"),
                    css_template=(ASSETS / "catalog.css").read_text(encoding="utf-8"),
                    js_on_load=(ASSETS / "catalog.js").read_text(encoding="utf-8"),
                    server_functions=[lookup],
                    apply_default_css=False,
                    padding=False,
                    **catalog.controls(),
                )
        demo.launch(
            server_name="127.0.0.1",
            server_port=args.port,
            share=False,
            show_error=False,
            footer_links=[],
            ssr_mode=False,
            blocked_paths=[str(Path.cwd()), *(str(path.resolve()) for path in sources if path)],
        )


if __name__ == "__main__":
    main()
