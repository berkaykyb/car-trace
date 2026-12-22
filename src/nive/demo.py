"""Build a read-only development catalog and render live comparisons."""

from __future__ import annotations

import base64
import io
import json
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from html import escape
from pathlib import Path
from types import MappingProxyType

from nive.assessment import PreparedCatalog, load_method, prepare_catalog, query_truths
from nive.cache import read_feature_cache, select_partition
from nive.data import ImageRecord, NiveArchive, catalog_sha256
from nive.errors import CarTraceError
from nive.evaluation import RankSummary
from nive.reporting import read_evaluation_run
from nive.splits import DEVELOPMENT_PROTOCOL, make_development_split
from nive.transforms import fit_center

METHODS = {"A": "OSNet", "B": "Merkezlemeli OSNet", "C": "OSNet + MLP"}


@dataclass(frozen=True, slots=True)
class RunSummary:
    run_id: str
    metrics: Mapping[str, RankSummary]
    examples: tuple[tuple[str, int], ...]


def read_summary(run: Path, catalogs: Mapping[str, PreparedCatalog]) -> RunSummary | None:
    """Accept metrics only for the verified method, queries, gallery and transform."""
    metrics = {}
    ranks = {}
    try:
        attempt = json.loads((run / "validation_run.json").read_text(encoding="utf-8"))
        if (
            not isinstance(attempt, dict)
            or attempt.get("attempt_id") != run.name
            or attempt.get("protocol_id") != DEVELOPMENT_PROTOCOL
        ):
            return None
        for method, catalog in catalogs.items():
            directory = run / method
            recorded = read_evaluation_run(directory, expected_protocol=DEVELOPMENT_PROTOCOL)
            meta = recorded.metadata
            if (
                meta.method != method
                or meta.transform_id != catalog.index.space.transform_id
                or meta.gallery_id != catalog_sha256(catalog.index.records)
                or tuple(row.truth for row in recorded.ranks) != query_truths(catalog.queries)
            ):
                return None
            raw = json.loads((directory / "metrics.json").read_text(encoding="utf-8"))
            if not isinstance(raw, dict) or raw.get("micro") != asdict(recorded.metrics.micro):
                return None
            metrics[method] = recorded.metrics.micro
            ranks[method] = [row.rank for row in recorded.ranks]
    except (OSError, ValueError, CarTraceError):
        return None

    examples: dict[str, int] = {}
    for position, (a, b, c) in enumerate(zip(ranks["A"], ranks["B"], ranks["C"], strict=True)):
        if c == 1 and min(a, b) > 1:
            examples.setdefault("C doğru aracı ilk sıraya çıkarıyor", position)
        if a == b == c == 1:
            examples.setdefault("Üç yöntem de ilk sırada doğru", position)
        if c <= 5 < min(a, b):
            examples.setdefault("Yalnızca C ilk beşte buluyor", position)
        if b <= 5 < c:
            examples.setdefault("B buluyor, C ilk beşte kaçırıyor", position)
        if min(a, b, c) > 5:
            examples.setdefault("Üç yöntem de ilk beşte kaçırıyor", position)
    return RunSummary(run.name, MappingProxyType(metrics), tuple(examples.items()))


@dataclass(frozen=True, slots=True)
class DemoCatalog:
    archive: NiveArchive
    catalogs: Mapping[str, PreparedCatalog]
    summary: RunSummary | None

    @classmethod
    def load(cls, archive: NiveArchive, train_cache: Path, run: Path) -> DemoCatalog:
        train = select_partition(archive.catalog(), "train")
        cache = read_feature_cache(
            train_cache, train, archive_sha256=archive.sha256, partition="train"
        )
        split = make_development_split(train, validation_ids=140, seed=42)
        center = fit_center(cache.features, split.fit)
        feature_id = str(cache.manifest["features_sha256"])
        try:
            config = json.loads((run / "training_config.json").read_text(encoding="utf-8"))
            seed, steps = config["seed"], config["steps"]
            linear, center_inputs = config["linear"], config["center_inputs"]
        except (OSError, ValueError, TypeError, KeyError) as exc:
            raise CarTraceError("Validation training configuration is missing or invalid") from exc
        if (
            type(seed) is not int
            or type(steps) is not int
            or steps < 1
            or type(linear) is not bool
            or type(center_inputs) is not bool
        ):
            raise CarTraceError("Validation training configuration has invalid values")
        catalogs = {}
        for method in METHODS:
            transform, space = load_method(
                center,
                feature_id=feature_id,
                method=method,
                checkpoint=run / "nive_mlp.pt",
                linear=linear,
                center_inputs=center_inputs,
                expected_step=steps,
                seed=seed,
            )
            catalogs[method] = prepare_catalog(
                cache.features, split.query, split.gallery, transform, space
            )
        return cls(archive, MappingProxyType(catalogs), read_summary(run, catalogs))

    def controls(self) -> dict[str, str]:
        queries = self.catalogs["A"].queries
        first = self.summary.examples[0][1] if self.summary and self.summary.examples else 0
        return {
            "queries": "".join(
                f'<option value="{i}" data-view="{escape(row.view_code)}"'
                f"{' selected' if i == first else ''}>Sorgu {i + 1} · {escape(row.view_code)}</option>"
                for i, row in enumerate(queries)
            ),
            "views": "".join(
                f"<option>{escape(code)}</option>"
                for code in sorted({q.view_code for q in queries})
            ),
            "examples": "".join(
                f'<option value="{i}">{escape(label)}</option>'
                for label, i in (self.summary.examples if self.summary else ())
            ),
            "summary": self.render_summary(),
        }

    def render_summary(self) -> str:
        if self.summary is None:
            return "<p>Koşu özeti kullanılamıyor. Metrik kaydı eksik veya katalogla uyumsuz.</p>"
        rows = "".join(
            f'<tr><th scope="row">{method} · {name}</th><td>{entry.rank1:.2%}</td>'
            f"<td>{entry.rank5:.2%}</td><td>{entry.mrr:.3f}</td></tr>"
            for method, name in METHODS.items()
            for entry in (self.summary.metrics[method],)
        )
        return (
            '<section class="trace-summary"><h2>Doğrulama koşusunun tamamı</h2>'
            f"<p>{escape(self.summary.run_id)} · {self.summary.metrics['A'].queries} sorgu</p>"
            '<table><thead><tr><th scope="col">Yöntem</th><th scope="col">Rank-1</th>'
            '<th scope="col">Rank-5</th><th scope="col">MRR</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></section>"
        )

    def lookup(self, position: int) -> dict[str, str]:
        # Only positions in the prepared catalog reach archive.read_rgb.
        queries = self.catalogs["A"].queries
        if type(position) is not int or not 0 <= position < len(queries):
            return {"error": "Bu sorgu doğrulama kataloğunda bulunamadı."}
        query = queries[position]
        try:
            gallery = {row.image_key: row for row in self.catalogs["A"].index.records}
            query_html = (
                self._photo(query, f"Sorgu {position + 1}")
                + f"<p>Görüntü kodu {escape(query.view_code)}</p>"
                + f'<p class="trace-truth">Doğru araç {query.vehicle_id}</p>'
            )
            panels = []
            for method, catalog in self.catalogs.items():
                candidates = catalog.rank(position)
                correct = next(
                    (row for row in candidates if row.vehicle_id == query.vehicle_id), None
                )
                cards = []
                for row in candidates[:5]:
                    correct_label = (
                        '<strong class="trace-truth">Doğru eşleşme</strong>'
                        if row == correct
                        else ""
                    )
                    card_class = "trace-card trace-match" if row == correct else "trace-card"
                    photo = self._photo(gallery[row.image_key], f"Araç {row.vehicle_id}")
                    cards.append(
                        f'<li class="{card_class}" data-rank="{row.rank}" data-vehicle="{row.vehicle_id}">'
                        f"{photo}<p><b>{row.rank} · {row.vehicle_id}</b> · {escape(row.view_code)}</p>"
                        f"<p>Benzerlik {row.similarity:.3f}</p>{correct_label}</li>"
                    )
                result = (
                    '<ol class="trace-candidates">' + "".join(cards) + "</ol>"
                    if cards
                    else "<p>Bu sorgu için uygun aday bulunamadı.</p>"
                )
                rank = ""
                if correct is None:
                    rank = "Galeri filtresinden sonra doğru araç için uygun fotoğraf yok."
                elif correct.rank > 5:
                    rank = f"Doğru araç ilk beşin dışında. Tam sıra {correct.rank}."
                panels.append(
                    f'<section class="trace-method" data-method="{method}"><h2>{method} · {METHODS[method]}</h2>'
                    f'{result}<p class="trace-truth trace-rank">{rank}</p></section>'
                )
        except CarTraceError:
            return {"error": "Sorgu işlenemedi. Arşiv ve koşu dosyalarını kontrol et."}
        return {"query": query_html, "panels": "".join(panels)}

    def _photo(self, record: ImageRecord, label: str) -> str:
        buffer = io.BytesIO()
        self.archive.read_rgb(record).save(buffer, format="JPEG", quality=87)
        data = base64.b64encode(buffer.getvalue()).decode("ascii")
        return (
            f'<button class="trace-photo" type="button" data-key="{escape(record.image_key)}" '
            f'aria-label="{escape(label)} fotoğrafını büyüt">'
            f'<img src="data:image/jpeg;base64,{data}" alt="{escape(label)}"></button>'
        )
