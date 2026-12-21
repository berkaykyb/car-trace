from dataclasses import replace

import numpy as np
import pytest

from nive.data import ImageRecord, Split
from nive.errors import CarTraceError
from nive.splits import make_development_split
from nive.transforms import baseline_space, fit_center


def test_validation_split_is_reproducible_and_each_query_has_an_opposite_view() -> None:
    train = tuple(
        ImageRecord(f"train/{identity}/{code}_{image}.jpg", Split.TRAIN, identity, code, index)
        for index, (identity, code, image) in enumerate(
            (identity, code, image)
            for identity in range(8)
            for code in (("EN",) if identity == 2 else ("EN", "S"))
            for image in range(2)
        )
    )
    split = make_development_split(train, validation_ids=4, seed=11)
    assert split == make_development_split(train, validation_ids=4, seed=11)
    assert len({row.vehicle_id for row in split.fit}) == 4
    assert len({row.vehicle_id for row in split.gallery}) == 4
    assert not {row.vehicle_id for row in split.fit} & {row.vehicle_id for row in split.query}
    assert len({row.image_key for row in (*split.fit, *split.query, *split.gallery)}) == len(train)
    for query in split.query:
        assert any(
            row.vehicle_id == query.vehicle_id and row.view_code != query.view_code
            for row in split.gallery
        )
    with pytest.raises(CarTraceError, match="only official training"):
        make_development_split((*train[:-1], replace(train[-1], split=Split.QUERY)))


def test_center_normalizes_before_fitting_and_ignores_nonfit_rows() -> None:
    rows = tuple(
        ImageRecord(f"fit_{index}.jpg", Split.TRAIN, index, "S", index) for index in range(2)
    )
    raw = np.array([[2, 0], [0, 3], [0, 12]], dtype=np.float32)
    center = fit_center(raw, rows)
    np.testing.assert_array_equal(center.mean, [0.5, 0.5])

    raw[2] = [-3, 4]
    assert fit_center(raw, rows).identity == center.identity
    np.testing.assert_allclose(center.transform(raw[0]), [2**-0.5, -(2**-0.5)])
    raw[0] = [-2, 0]
    new_center = fit_center(raw, rows)
    assert baseline_space("A", "features", center) == baseline_space("A", "features", new_center)
    assert baseline_space("B", "features", center) != baseline_space("B", "features", new_center)
