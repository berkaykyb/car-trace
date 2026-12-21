from pathlib import Path

import numpy as np
import openvino as ov
import pytest
from openvino import opset13
from PIL import Image

from nive.encoder import (
    INPUT_SHAPE,
    OSNET_BYTES,
    OsnetEncoder,
    _encode_batches,
    preprocess_rgb,
    validate_embedding,
)
from nive.errors import CarTraceError


def test_preprocess_preserves_rgb_order_and_pixel_scale() -> None:
    image = Image.new("RGB", (2, 2))
    image.putdata([(255, 0, 0), (0, 255, 0), (0, 0, 255), (9, 83, 179)])
    result = preprocess_rgb(image)

    assert result.shape == INPUT_SHAPE
    assert result.dtype == np.float32
    assert result.flags.c_contiguous
    np.testing.assert_array_equal(result[0, :, 0, 0], [255, 0, 0])
    np.testing.assert_array_equal(result[0, :, 0, -1], [0, 255, 0])
    np.testing.assert_array_equal(result[0, :, -1, 0], [0, 0, 255])
    np.testing.assert_array_equal(result[0, :, -1, -1], [9, 83, 179])


def test_valid_embedding_is_a_detached_raw_copy() -> None:
    original = np.full((1, 512), 2.0, dtype=np.float32)
    result = validate_embedding(original, image_key="sample")
    original.fill(0)

    np.testing.assert_array_equal(result, np.full(512, 2.0, dtype=np.float32))


@pytest.mark.parametrize("bad_value", [0.0, 1e-18, float("inf"), float("nan")])
def test_invalid_embedding_identifies_the_image(bad_value: float) -> None:
    with pytest.raises(CarTraceError, match="image.jpg"):
        validate_embedding(np.full((1, 512), bad_value, dtype=np.float32), image_key="image.jpg")


def test_wrong_model_digest_is_checked_before_compilation(tmp_path: Path) -> None:
    path = tmp_path / "wrong.onnx"
    with path.open("wb") as handle:
        handle.truncate(OSNET_BYTES)

    with pytest.raises(CarTraceError, match="SHA-384 mismatch"):
        OsnetEncoder(path)


def test_async_cpu_queue_preserves_row_identity_and_matches_sync() -> None:
    parameter = opset13.parameter(INPUT_SHAPE, np.float32)
    means = opset13.reduce_mean(parameter, opset13.constant([2, 3], np.int64), False)
    weights = opset13.constant(np.ones((3, 512), dtype=np.float32))
    compiled = ov.Core().compile_model(
        ov.Model([opset13.matmul(means, weights, False, False)], [parameter]), "CPU"
    )
    images = [Image.new("RGB", (3, 4), color) for color in [(1, 2, 3), (9, 2, 8), (5, 6, 7)]]
    try:
        expected = {
            index: validate_embedding(
                compiled([preprocess_rgb(image)])[compiled.output(0)], image_key=str(index)
            )
            for index, image in enumerate(images)
        }
        order = [2, 0, 1]
        actual = dict(
            _encode_batches(compiled, ((index, str(index), images[index]) for index in order), 2)
        )
        assert set(actual) == set(expected)
        for index in actual:
            np.testing.assert_array_equal(actual[index], expected[index])
    finally:
        for image in images:
            image.close()
