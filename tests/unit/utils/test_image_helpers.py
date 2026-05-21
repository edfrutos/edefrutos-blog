"""Tests unitarios de image_helpers."""

from __future__ import annotations

import io

from PIL import Image

from utils.image_helpers import (
    optimize_image_bytes_for_upload,
    optimize_image_variants_for_upload,
)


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


def _assert_jpeg(data: bytes) -> None:
    assert data.startswith(b'\xff\xd8')


def _assert_webp(data: bytes) -> None:
    assert data[:4] == b'RIFF'
    assert data[8:12] == b'WEBP'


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


def test_variants_large_rgb_jpeg_and_webp_under_budget():
    raw = _image_bytes(2000, 1500)
    variants = optimize_image_variants_for_upload(raw, max_bytes=200_000)
    _assert_jpeg(variants.jpeg)
    _assert_webp(variants.webp)
    assert len(variants.jpeg) <= 200_000
    assert len(variants.webp) <= 200_000


def test_variants_rgba_png_produces_valid_outputs():
    raw = _image_bytes(400, 300, mode='RGBA', fmt='PNG')
    variants = optimize_image_variants_for_upload(raw)
    _assert_jpeg(variants.jpeg)
    _assert_webp(variants.webp)


def test_variants_small_image_both_formats():
    raw = _image_bytes(100, 100)
    variants = optimize_image_variants_for_upload(raw)
    _assert_jpeg(variants.jpeg)
    _assert_webp(variants.webp)
    assert len(variants.jpeg) > 0
    assert len(variants.webp) > 0


def test_variants_low_max_bytes_best_effort():
    raw = _image_bytes(800, 600)
    variants = optimize_image_variants_for_upload(raw, max_bytes=500)
    _assert_jpeg(variants.jpeg)
    _assert_webp(variants.webp)
    assert len(variants.jpeg) > 0
    assert len(variants.webp) > 0


def test_legacy_wrapper_matches_variants_jpeg():
    for raw in (
        _image_bytes(2000, 1500),
        _image_bytes(400, 300, mode='RGBA', fmt='PNG'),
    ):
        assert optimize_image_bytes_for_upload(raw) == optimize_image_variants_for_upload(raw).jpeg
