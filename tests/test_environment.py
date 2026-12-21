import numpy as np
import openvino as ov
import pytest
import torch
from openvino import opset13
from PIL import Image

import nive

pytestmark = pytest.mark.smoke


def test_import_installed_package() -> None:
    assert nive.__name__ == "nive"


def test_rgb_conversion_to_array() -> None:
    image = Image.new("RGB", (4, 3), (17, 53, 91))
    pixels = np.asarray(image)

    assert pixels.shape == (3, 4, 3)
    assert pixels.dtype == np.uint8
    np.testing.assert_array_equal(pixels[0, 0], [17, 53, 91])


def test_openvino_runs_a_cpu_model() -> None:
    inputs = opset13.parameter([1, 2], np.float32)
    offset = opset13.constant(np.array([[2.0, -1.0]], dtype=np.float32))
    model = ov.Model([opset13.add(inputs, offset)], [inputs])
    compiled = ov.Core().compile_model(model, "CPU")

    result = compiled([np.array([[1.0, 4.0]], dtype=np.float32)])

    np.testing.assert_array_equal(result[compiled.output(0)], [[3.0, 3.0]])


def test_pytorch_cpu_forward_and_backward() -> None:
    assert torch.version.cuda is None
    assert torch.version.hip is None

    values = torch.tensor([2.0, -3.0], device="cpu", requires_grad=True)
    loss = values.square().sum()
    loss.backward()

    torch.testing.assert_close(loss, torch.tensor(13.0))
    assert values.grad is not None
    torch.testing.assert_close(values.grad, torch.tensor([4.0, -6.0]))
