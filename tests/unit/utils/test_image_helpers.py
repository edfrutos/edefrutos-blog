"""Tests unitarios de image_helpers."""

from __future__ import annotations

import io
import os

from PIL import Image

from utils.image_helpers import (
    avif_url_for_jpeg,
    build_responsive_image_html,
    optimize_image_bytes_for_upload,
    optimize_image_variants_for_upload,
    webp_url_for_jpeg,
)
from tests.unit.conftest import requires_avif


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


def _assert_avif(data: bytes) -> None:
    assert len(data) > 12
    assert data[4:8] == b'ftyp'
    assert b'avif' in data[8:16] or b'avis' in data[8:16]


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


def test_webp_url_returns_none_for_avatars_path(app):
    with app.app_context():
        assert webp_url_for_jpeg('uploads/avatars/x.jpg') is None


def test_webp_url_returns_none_for_png(app):
    with app.app_context():
        assert webp_url_for_jpeg('uploads/x.png') is None


def test_webp_url_returns_none_without_companion(app):
    with app.app_context():
        uploads = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(uploads, exist_ok=True)
        path = os.path.join(uploads, 'pair.jpg')
        with open(path, 'wb') as f:
            f.write(b'x')
        try:
            assert webp_url_for_jpeg('uploads/pair.jpg') is None
        finally:
            os.remove(path)


def test_webp_url_returns_url_when_companion_exists(app):
    with app.app_context():
        uploads = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(uploads, exist_ok=True)
        jpg_path = os.path.join(uploads, 'pair.jpg')
        webp_path = os.path.join(uploads, 'pair.webp')
        with open(jpg_path, 'wb') as f:
            f.write(b'x')
        with open(webp_path, 'wb') as f:
            f.write(b'x')
        try:
            result = webp_url_for_jpeg('uploads/pair.jpg')
            assert result is not None
            assert 'pair.webp' in result
            assert result.startswith('/static/')
        finally:
            os.remove(jpg_path)
            os.remove(webp_path)


@requires_avif
def test_variants_includes_avif_when_codec_available():
    raw = _image_bytes(2000, 1500)
    variants = optimize_image_variants_for_upload(raw, max_bytes=200_000)
    assert variants.avif is not None
    _assert_avif(variants.avif)
    assert len(variants.avif) <= 200_000


def test_avif_url_returns_none_for_avatars_path(app):
    with app.app_context():
        assert avif_url_for_jpeg('uploads/avatars/x.jpg') is None


def test_avif_url_returns_none_without_companion(app):
    with app.app_context():
        uploads = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(uploads, exist_ok=True)
        path = os.path.join(uploads, 'pair.jpg')
        with open(path, 'wb') as f:
            f.write(b'x')
        try:
            assert avif_url_for_jpeg('uploads/pair.jpg') is None
        finally:
            os.remove(path)


def test_avif_url_returns_url_when_companion_exists(app):
    with app.app_context():
        uploads = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(uploads, exist_ok=True)
        jpg_path = os.path.join(uploads, 'pair.jpg')
        avif_path = os.path.join(uploads, 'pair.avif')
        with open(jpg_path, 'wb') as f:
            f.write(b'x')
        with open(avif_path, 'wb') as f:
            f.write(b'x')
        try:
            result = avif_url_for_jpeg('uploads/pair.jpg')
            assert result is not None
            assert 'pair.avif' in result
            assert result.startswith('/static/')
        finally:
            os.remove(jpg_path)
            os.remove(avif_path)


def test_build_responsive_image_html_emits_avif_and_webp(app):
    with app.app_context():
        uploads = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(uploads, exist_ok=True)
        for name in ('triple.jpg', 'triple.webp', 'triple.avif'):
            with open(os.path.join(uploads, name), 'wb') as f:
                f.write(b'x')
        try:
            html = build_responsive_image_html(
                '/static/uploads/triple.jpg',
                ' alt="demo" class="center"',
            )
            assert '<picture>' in html
            assert 'image/avif' in html
            assert 'triple.avif' in html
            assert 'image/webp' in html
            assert 'triple.webp' in html
            assert html.index('image/avif') < html.index('image/webp')
        finally:
            for name in ('triple.jpg', 'triple.webp', 'triple.avif'):
                os.remove(os.path.join(uploads, name))
