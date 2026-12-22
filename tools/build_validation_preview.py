"""Render a local, share-free preview of recorded NiVe1303 development rankings."""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import io
import json
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path
from zipfile import ZipFile

from nive.data import Split, catalog_sha256, open_nive_archive
from nive.splits import DEVELOPMENT_PROTOCOL, make_development_split

METHODS = ("A", "B", "C")
PREFIX = "nive1303-v1-validation/grid-01-seed-42-attempt-01/"


def read_tables(
    bundle: ZipFile, method: str, query_keys: list[str]
) -> tuple[dict[str, dict[str, str]], dict[str, list[dict[str, str]]], str, dict[str, float]]:
    prefix = f"{PREFIX}{method}/"
    manifest = json.loads(bundle.read(prefix + "manifest.json"))
    if (
        manifest["run"]["protocol_id"] != DEVELOPMENT_PROTOCOL
        or manifest["run"]["method"] != method
        or manifest["expected_query_keys"] != query_keys
    ):
        raise ValueError(f"{method} evaluation does not match the development queries")
    files = {}
    for name in ("ranks.csv", "predictions.csv"):
        raw = bundle.read(prefix + name)
        if hashlib.sha256(raw).hexdigest() != manifest["sha256"][name]:
            raise ValueError(f"{method}/{name} does not match its manifest")
        files[name] = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    by_query = {row["image_key"]: row for row in files["ranks.csv"]}
    if list(by_query) != query_keys or len(files["ranks.csv"]) != len(query_keys):
        raise ValueError(f"{method} rank table does not cover all development queries")
    predictions: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in files["predictions.csv"]:
        predictions[row["query_key"]].append(row)
    if predictions.keys() != by_query.keys():
        raise ValueError(f"{method} prediction table does not cover all development queries")
    metrics = json.loads(bundle.read(prefix + "metrics.json"))["micro"]
    true_ranks = [int(row["true_rank"]) for row in by_query.values()]
    if (
        metrics["queries"] != len(true_ranks)
        or metrics["rank1_hits"] != sum(rank == 1 for rank in true_ranks)
        or metrics["rank5_hits"] != sum(rank <= 5 for rank in true_ranks)
    ):
        raise ValueError(f"{method} metrics do not match the recorded ranks")
    return by_query, predictions, manifest["run"]["gallery_id"], metrics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("recorded_runs", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with open_nive_archive(args.archive) as archive, ZipFile(args.recorded_runs) as bundle:
        rows = tuple(row for row in archive.catalog() if row.split is Split.TRAIN)
        split = make_development_split(rows, validation_ids=140, seed=42)
        queries = {row.image_key: row for row in split.query}
        gallery = {row.image_key: row for row in split.gallery}
        query_keys = list(queries)
        gallery_digest = catalog_sha256(split.gallery)
        tables = {method: read_tables(bundle, method, query_keys) for method in METHODS}
        if any(table[2] != gallery_digest for table in tables.values()):
            raise ValueError("The recorded gallery does not match the development split")

        images: dict[str, str] = {}

        def add_image(key: str) -> None:
            if key not in images:
                row = queries[key] if key in queries else gallery[key]
                buffer = io.BytesIO()
                archive.read_rgb(row).save(buffer, format="JPEG", quality=88)
                images[key] = "data:image/jpeg;base64," + base64.b64encode(
                    buffer.getvalue()
                ).decode("ascii")

        examples = []
        seen: set[int] = set()
        scenarios: tuple[tuple[str, Callable[[int, int, int], bool]], ...] = (
            ("C doğru aracı ilk sıraya çıkarıyor", lambda a, b, c: c == 1 and a > 1 and b > 1),
            ("Üç yöntem de ilk sırada doğru", lambda a, b, c: a == b == c == 1),
            ("C ilk beşe giriyor, A ve B kaçırıyor", lambda a, b, c: a > 5 and b > 5 and c <= 5),
            ("B buluyor, C ilk beşte kaçırıyor", lambda a, b, c: b <= 5 < c),
            ("Üç yöntem de ilk beşte kaçırıyor", lambda a, b, c: min(a, b, c) > 5),
        )
        for caption, matches in scenarios:
            for key, query in queries.items():
                ranks = [int(tables[method][0][key]["true_rank"]) for method in METHODS]
                if query.vehicle_id in seen or not matches(*ranks):
                    continue
                seen.add(query.vehicle_id)
                add_image(key)
                methods = {}
                for method, true_rank in zip(METHODS, ranks, strict=True):
                    candidates = []
                    for row in tables[method][1][key]:
                        image_key = row["image_key"]
                        photo = gallery[image_key]
                        if (
                            row["method"] != method
                            or photo.view_code == query.view_code
                            or photo.vehicle_id != int(row["vehicle_id"])
                            or photo.view_code != row["view_code"]
                        ):
                            raise ValueError(
                                "Candidate falls outside the selected gallery protocol"
                            )
                        add_image(image_key)
                        candidates.append(
                            {
                                "image": image_key,
                                "id": photo.vehicle_id,
                                "view": photo.view_code,
                                "score": float(row["similarity"]),
                                "rank": int(row["rank"]),
                            }
                        )
                    hits = [item["rank"] for item in candidates if item["id"] == query.vehicle_id]
                    if (
                        [item["rank"] for item in candidates] != list(range(1, 6))
                        or len({item["id"] for item in candidates}) != 5
                        or hits != ([true_rank] if true_rank <= 5 else [])
                    ):
                        raise ValueError("Recorded predictions and true rank disagree")
                    methods[method] = {"trueRank": true_rank, "candidates": candidates}
                examples.append(
                    {
                        "label": caption,
                        "image": key,
                        "id": query.vehicle_id,
                        "view": query.view_code,
                        "methods": methods,
                    }
                )
                break
            else:
                raise ValueError(f"No recorded query for example: {caption}")

    data = {
        "examples": examples,
        "images": images,
        "metrics": {method: tables[method][3] for method in METHODS},
        "queryCount": len(queries),
        "galleryVehicles": len({row.vehicle_id for row in gallery.values()}),
    }
    template = Path(__file__).with_name("validation_preview.html").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=True, allow_nan=False).replace("<", r"\u003c")
    if template.count("__CAR_TRACE_PAYLOAD__") != 1:
        raise ValueError("Missing or ambiguous preview payload slot")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        out.write(template.replace("__CAR_TRACE_PAYLOAD__", payload))
    print(f"{len(examples)} examples, {len(images)} images, {args.output}")


if __name__ == "__main__":
    main()
