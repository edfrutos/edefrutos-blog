"""Tests unitarios de image_helpers."""

from __future__ import annotations

import io

from PIL import Image

from utils.image_helpers import optimize_image_bytes_for_upload


def _image_bytes(
    width: int,
    height: int,
    mode: str = 'RGB',
    fmt: str = 'JPEG',
) -> bytes:
    img = Image.new(mode, (width, height), color=(100, 120, 140))
    buf = io.BytesIO()
    if fmt == 'JPEG':
        if mode != 'RGB':
            img = img.convert('RGB')
        img.save(buf, format='JPEG')
    else:
        img.save(buf, format=fmt)
    return buf.getvalue()


def test_large_rgb_jpeg_under_max_bytes():
    raw = _image_bytes(2000, 1500)
    out = optimize_image_bytes_for_upload(raw, max_bytes=200_000)
    assert out.startswith(b'\xff\xd8')
    assert len(out) <= 200_000


def test_rgba_converts_to_jpeg():
    raw = _image_bytes(400, 300, mode='RGBA', fmt='PNG')
    out = optimize_image_bytes_for_upload(raw)
    assert out.startswith(b'\xff\xd8')


def test_small_image_still_jpeg():
    raw = _image_bytes(100, 100)
    out = optimize_image_bytes_for_upload(raw)
    assert out.startswith(b'\xff\xd8')
    assert len(out) > 0


def test_low_max_bytes_returns_best_effort_jpeg():
    raw = _image_bytes(800, 600)
    out = optimize_image_bytes_for_upload(raw, max_bytes=500)
    assert out.startswith(b'\xff\xd8')
    assert len(out) > 0
