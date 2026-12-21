"""Fixed RGB OSNet encoder for vehicle-reid-0001."""

from __future__ import annotations

import hashlib
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from itertools import batched
from pathlib import Path
from queue import SimpleQueue
from typing import cast

import numpy as np
import openvino as ov  # type: ignore[import-untyped]
from numpy.typing import NDArray
from PIL import Image

from nive.errors import CarTraceError

OSNET_SHA384 = "0515ce72f653c39780d5b87dfed7255d396dd2b1e8b6e91fbaacdfad1da189166343157273c02f3b0fede3050ef7abb7"
OSNET_BYTES = 8_836_743
INPUT_SHAPE = (1, 3, 208, 208)
EMBEDDING_SIZE = 512
PREPROCESS_ID = "pillow-rgb-bilinear-208-f32-nchw-0-255-v1"
FloatArray = NDArray[np.float32]


@dataclass(frozen=True, slots=True)
class EncoderProfile:
    model_sha384: str
    preprocess: str
    openvino: str
    device: str
    precision: str
    input_consumers: tuple[str, ...]


def preprocess_rgb(image: Image.Image) -> FloatArray:
    """Convert with Pillow and retain the ONNX model's unscaled RGB pixel values."""
    rgb = image.convert("RGB").resize((208, 208), Image.Resampling.BILINEAR)
    pixels = np.asarray(rgb, dtype=np.float32)
    return np.ascontiguousarray(pixels.transpose(2, 0, 1)[None, ...])


def validate_embedding(array: FloatArray, *, image_key: str) -> FloatArray:
    if array.shape != (1, EMBEDDING_SIZE) or array.dtype != np.float32:
        raise CarTraceError(f"Expected an FP32 (1, 512) embedding for {image_key!r}")
    vector = array[0]
    if not np.isfinite(vector).all() or np.linalg.norm(vector.astype(np.float64)) < 1e-8:
        raise CarTraceError(f"Embedding is non-finite or near zero for {image_key!r}")
    return np.array(vector, dtype=np.float32, copy=True)


class OsnetEncoder:
    def __init__(self, path: Path) -> None:
        try:
            if path.stat().st_size != OSNET_BYTES:
                raise CarTraceError("Unexpected vehicle-reid-0001 ONNX file size")
            with path.open("rb") as weight_file:
                digest = hashlib.file_digest(weight_file, "sha384").hexdigest()
        except OSError as exc:
            raise CarTraceError("Cannot read vehicle-reid-0001 ONNX weights") from exc
        if digest != OSNET_SHA384:
            raise CarTraceError(f"vehicle-reid-0001 ONNX SHA-384 mismatch: {digest}")

        try:
            core = ov.Core()
            model = core.read_model(path)
            if (
                len(model.inputs) != 1
                or len(model.outputs) != 1
                or model.input().element_type != ov.Type.f32
                or model.output().element_type != ov.Type.f32
            ):
                raise CarTraceError("The ONNX input or output contract does not match OSNet")
            if not model.input().partial_shape.compatible(ov.PartialShape(list(INPUT_SHAPE))):
                raise CarTraceError("The ONNX input does not support a 1×3×208×208 RGB tensor")
            model.reshape({0: list(INPUT_SHAPE)})
            if tuple(model.output().shape) != (1, EMBEDDING_SIZE):
                raise CarTraceError("The reshaped ONNX model did not produce one 512-value row")
            input_consumers = tuple(
                sorted(
                    edge.get_node().get_type_name() for edge in model.input().get_target_inputs()
                )
            )
            self._compiled = core.compile_model(
                model, "CPU", {"INFERENCE_PRECISION_HINT": "f32", "PERFORMANCE_HINT": "LATENCY"}
            )
            execution_precision = self._compiled.get_property("INFERENCE_PRECISION_HINT")
            if execution_precision != ov.Type.f32:
                raise CarTraceError(f"OpenVINO CPU did not report f32: {execution_precision!r}")
            self._request = self._compiled.create_infer_request()
        except RuntimeError as exc:
            raise CarTraceError("OpenVINO CPU could not load vehicle-reid-0001") from exc

        self.profile = EncoderProfile(
            digest, PREPROCESS_ID, ov.get_version(), "CPU", "f32", input_consumers
        )

    def encode(self, image: Image.Image, *, image_key: str = "<image>") -> FloatArray:
        """Return an independent, unnormalized FP32 feature row."""
        try:
            pixels = preprocess_rgb(image)
            self._request.infer({0: pixels})
            result = cast(FloatArray, self._request.get_output_tensor().data)
        except (OSError, RuntimeError) as exc:
            raise CarTraceError(f"Cannot encode {image_key!r}") from exc
        return validate_embedding(result, image_key=image_key)

    def encode_many(
        self, images: Iterable[tuple[int, str, Image.Image]], *, requests: int = 4
    ) -> Iterator[tuple[int, FloatArray]]:
        """Yield verified features in completion order, carrying their original row indices."""
        return _encode_batches(self._compiled, images, requests)


def _encode_batches(
    compiled: ov.CompiledModel,
    images: Iterable[tuple[int, str, Image.Image]],
    requests: int,
) -> Iterator[tuple[int, FloatArray]]:
    if not 1 <= requests <= 16:
        raise CarTraceError("Concurrent OpenVINO requests must be between 1 and 16")
    queue = ov.AsyncInferQueue(compiled, jobs=requests)
    completed: SimpleQueue[tuple[int, FloatArray] | CarTraceError] = SimpleQueue()

    def receive(request: ov.InferRequest, metadata: tuple[int, str]) -> None:
        row, key = metadata
        try:
            output = cast(FloatArray, request.get_output_tensor().data)
            completed.put((row, validate_embedding(output, image_key=key)))
        except CarTraceError as exc:
            completed.put(exc)
        except (RuntimeError, ValueError) as exc:
            failure = CarTraceError(f"Cannot collect OpenVINO row for {key!r}")
            failure.__cause__ = exc
            completed.put(failure)

    queue.set_callback(receive)
    inputs = ((index, key, preprocess_rgb(image)) for index, key, image in images)
    for group in batched(inputs, requests):
        try:
            for index, key, pixels in group:
                queue.start_async({0: pixels}, userdata=(index, key), share_inputs=False)
            queue.wait_all()
        except RuntimeError as exc:
            raise CarTraceError("OpenVINO CPU batch inference failed") from exc
        if completed.qsize() != len(group):
            raise CarTraceError("OpenVINO did not return exactly one result per requested row")
        for _ in group:
            result = completed.get_nowait()
            if isinstance(result, CarTraceError):
                raise result
            yield result
