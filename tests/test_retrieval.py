from dataclasses import replace

import numpy as np
import pytest

from nive.data import ImageRecord, Split
from nive.errors import CarTraceError
from nive.evaluation import QueryTruth, rank_query
from nive.retrieval import EmbeddingSpace, GalleryIndex, QueryVector, normalize_embeddings, search

SPACE = EmbeddingSpace("A", "osnet-test")


def make_index(ids: list[int], views: list[str], raw_vectors: list[list[float]]) -> GalleryIndex:
    rows = tuple(
        ImageRecord(f"{index}.jpg", Split.GALLERY, vehicle, view, index)
        for index, (vehicle, view) in enumerate(zip(ids, views, strict=True))
    )
    return GalleryIndex(normalize_embeddings(np.array(raw_vectors, dtype=np.float32)), rows, SPACE)


def test_filters_all_matching_views_and_sorts_numeric_identity_ties() -> None:
    gallery = make_index(
        [99, 10, 2, 2, 10, 7],
        ["N", "S", "EN", "S", "EN", "S"],
        [[1, 0], [1, 0], [1, 0], [1, 0], [0, 1], [0, 1]],
    )
    query = QueryVector(np.array([1, 0], dtype=np.float32), SPACE)
    full = search(query, gallery, "N", k=None)

    assert [row.vehicle_id for row in full] == [2, 10, 7]
    assert [row.image_key for row in full] == ["2.jpg", "1.jpg", "5.jpg"]
    assert all(row.view_code != "N" for row in full)
    assert search(query, gallery, "N", k=2) == full[:2]
    assert search(query, gallery, None, external=True)[2].vehicle_id == 99
    assert rank_query(QueryTruth("query", 7, "N"), full).rank == 3
    assert rank_query(QueryTruth("query", 2, "N"), full).rank == 1
    assert search(query, gallery, "N", k=None) == full


def test_invalid_query_and_empty_eligible_gallery() -> None:
    gallery = make_index([1], ["N"], [[1.0, 0.0]])
    query = QueryVector(np.array([1, 0], dtype=np.float32), SPACE)
    assert search(query, gallery, "N") == ()
    with pytest.raises(CarTraceError, match="must have a view code"):
        search(query, gallery, None)
    with pytest.raises(CarTraceError, match="Unknown query view"):
        search(query, gallery, "other", external=True)
    with pytest.raises(CarTraceError, match="embedding spaces"):
        search(replace(query, space=EmbeddingSpace("B", "other")), gallery, "S")
    with pytest.raises(CarTraceError, match="dimension"):
        search(replace(query, values=np.ones(3, dtype=np.float32)), gallery, "S")
    with pytest.raises(CarTraceError, match="finite FP32"):
        search(replace(query, values=np.array([np.nan, 1], dtype=np.float32)), gallery, "S")


def test_gallery_owns_validated_vectors() -> None:
    matrix = np.array([[1, 0]], dtype=np.float32)
    records = (ImageRecord("gallery.jpg", Split.GALLERY, 42, "S", 0),)
    gallery = GalleryIndex(matrix, records, SPACE)
    matrix[:] = 0

    np.testing.assert_array_equal(gallery.vectors, [[1, 0]])
    with pytest.raises(CarTraceError, match="L2 normalized"):
        GalleryIndex(matrix, records, SPACE)


def test_matches_independent_loop_across_random_small_galleries() -> None:
    rng = np.random.default_rng(41)
    for _ in range(25):
        matrix = normalize_embeddings(rng.normal(size=(35, 12)).astype(np.float32))
        query_values = normalize_embeddings(rng.normal(size=12).astype(np.float32))
        records = tuple(
            ImageRecord(f"{index}.jpg", Split.GALLERY, int(vehicle), str(view), index)
            for index, (vehicle, view) in enumerate(
                zip(
                    rng.integers(1, 12, size=35),
                    rng.choice(["N", "S", "EN", "ES"], 35),
                    strict=True,
                )
            )
        )
        gallery = GalleryIndex(matrix, records, SPACE)
        result = search(QueryVector(query_values, SPACE), gallery, "N", None)
        expected: dict[int, tuple[float, str]] = {}
        for index, record in enumerate(records):
            if record.view_code == "N":
                continue
            score = float(np.dot(matrix[index], query_values))
            previous = expected.get(record.vehicle_id)
            if previous is None or score > previous[0]:
                expected[record.vehicle_id] = (score, record.image_key)
        order = sorted(expected, key=lambda identity: (-expected[identity][0], identity))

        assert [(row.vehicle_id, row.image_key) for row in result] == [
            (identity, expected[identity][1]) for identity in order
        ]
        np.testing.assert_allclose(
            [row.similarity for row in result],
            [expected[identity][0] for identity in order],
            atol=1e-7,
        )
