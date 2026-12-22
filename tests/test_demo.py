from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import Mock

import numpy as np
from PIL import Image

from nive.assessment import PreparedCatalog, prepare_catalog, query_truths
from nive.data import ImageRecord, NiveArchive, Split, catalog_sha256
from nive.demo import METHODS, DemoCatalog, read_summary
from nive.reporting import RunMetadata, write_evaluation_run
from nive.retrieval import EmbeddingSpace, normalize_embeddings
from nive.splits import DEVELOPMENT_PROTOCOL


def _catalogs(gallery_view: str = "S") -> dict[str, PreparedCatalog]:
    query = (ImageRecord("query.jpg", Split.QUERY, 6, "EN", 0),)
    gallery = tuple(ImageRecord(f"{i}.jpg", Split.GALLERY, i, gallery_view, i) for i in range(1, 7))
    features = np.ones((7, 2), dtype=np.float32)
    return {
        method: prepare_catalog(
            features, query, gallery, normalize_embeddings, EmbeddingSpace(method, method)
        )
        for method in METHODS
    }


def test_catalog_hides_truth_until_reveal_and_handles_filtered_gallery() -> None:
    archive = Mock(spec=NiveArchive)
    archive.read_rgb.return_value = Image.new("RGB", (32, 32))
    demo = DemoCatalog(archive, _catalogs(), None)
    for bad_position in (-1, 1, "0", True):
        request = demo.lookup(bad_position)  # type: ignore[arg-type]
        assert "error" in request
    archive.read_rgb.assert_not_called()
    result = demo.lookup(0)
    assert result["panels"].count('data-rank="5"') == 3
    assert result["panels"].count("Tam sıra 6") == 3
    assert 'class="trace-truth">Doğru araç 6' in result["query"]
    assert 'data-vehicle="6"' not in result["panels"]

    empty = DemoCatalog(archive, _catalogs(gallery_view="EN"), None)
    assert empty.lookup(0)["panels"].count("uygun aday bulunamadı") == 3


def test_summary_rejects_changed_run_identity_and_unverified_metrics(tmp_path: Path) -> None:
    catalogs = _catalogs()
    run = tmp_path / "synthetic-attempt"
    run.mkdir()
    attempt_file = run / "validation_run.json"
    attempt = {"attempt_id": run.name, "protocol_id": DEVELOPMENT_PROTOCOL}
    attempt_file.write_text(json.dumps(attempt), encoding="utf-8")
    for method, catalog in catalogs.items():
        meta = RunMetadata(
            method,
            DEVELOPMENT_PROTOCOL,
            catalog_sha256(catalog.index.records),
            method,
            catalog.index.space.transform_id,
        )
        write_evaluation_run(
            run / method, meta, query_truths(catalog.queries), {"query.jpg": catalog.rank(0)}
        )
    summary = read_summary(run, catalogs)
    assert summary is not None
    assert summary.run_id == run.name
    assert summary.metrics["C"].mrr == 1 / 6

    attempt_file.write_text(json.dumps(attempt | {"attempt_id": "other"}), encoding="utf-8")
    assert read_summary(run, catalogs) is None
    attempt_file.write_text(json.dumps(attempt), encoding="utf-8")
    metrics_file = run / "C" / "metrics.json"
    metrics = json.loads(metrics_file.read_text(encoding="utf-8"))
    metrics["micro"]["mrr"] = 0
    metrics_file.write_text(json.dumps(metrics), encoding="utf-8")
    assert read_summary(run, catalogs) is None
