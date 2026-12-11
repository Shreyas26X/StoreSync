"""Checks that pyzbar can decode generated EAN-13 barcodes, including rotated, blurred and dim ones.

This uses synthetic images, so it proves the decoding pipeline works but is NOT a measure of
real-webcam accuracy (which depends on lighting, focus and camera quality).
"""
import io
import random

import pytest

np = pytest.importorskip("numpy")
cv2 = pytest.importorskip("cv2")
pyzbar = pytest.importorskip("pyzbar.pyzbar")
barcode_lib = pytest.importorskip("barcode")
from barcode.writer import ImageWriter  # noqa: E402


def _render(value):
    buffer = io.BytesIO()
    barcode_lib.EAN13(value, writer=ImageWriter()).write(buffer, {"write_text": False})
    return cv2.imdecode(np.frombuffer(buffer.getvalue(), np.uint8), cv2.IMREAD_GRAYSCALE)


def _degrade(image, rng):
    h, w = image.shape
    canvas = np.full((h * 2, int(w * 1.6)), 235, np.uint8)
    y, x = (canvas.shape[0] - h) // 2, (canvas.shape[1] - w) // 2
    canvas[y:y + h, x:x + w] = image
    matrix = cv2.getRotationMatrix2D((canvas.shape[1] / 2, canvas.shape[0] / 2),
                                     rng.uniform(-8, 8), rng.uniform(0.7, 1.1))
    canvas = cv2.warpAffine(canvas, matrix, canvas.shape[::-1], borderValue=235)
    canvas = cv2.GaussianBlur(canvas, (5, 5), 0)
    return (canvas * rng.uniform(0.6, 1.0)).astype(np.uint8)


def test_generated_barcodes_decode_correctly():
    rng = random.Random(1)
    failures = 0
    for _ in range(30):
        value = "".join(rng.choice("0123456789") for _ in range(12))
        expected = barcode_lib.EAN13(value).get_fullcode()
        found = [c.data.decode() for c in pyzbar.decode(_degrade(_render(value), rng))]
        failures += expected not in found
    assert failures == 0
