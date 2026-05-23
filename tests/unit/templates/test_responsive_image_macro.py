"""Tests del macro responsive_image."""

from __future__ import annotations

import os

_MACRO_SNIPPET = (
    "{% from 'macros/images.html' import responsive_image %}"
    "{{ responsive_image(jpeg_url, alt=alt) }}"
)


def _render_macro(app, *, jpeg_url: str, alt: str = 'title') -> str:
    with app.app_context():
        tmpl = app.jinja_env.from_string(_MACRO_SNIPPET)
        return tmpl.render(jpeg_url=jpeg_url, alt=alt)


def test_responsive_image_with_webp_companion(app):
    uploads = os.path.join(app.root_path, 'static', 'uploads')
    os.makedirs(uploads, exist_ok=True)
    jpg_path = os.path.join(uploads, 'feat.jpg')
    webp_path = os.path.join(uploads, 'feat.webp')
    with open(jpg_path, 'wb') as f:
        f.write(b'x')
    with open(webp_path, 'wb') as f:
        f.write(b'x')
    try:
        html = _render_macro(app, jpeg_url='/static/uploads/feat.jpg')
        assert '<picture>' in html
        assert 'image/webp' in html
        assert 'feat.webp' in html
    finally:
        os.remove(jpg_path)
        os.remove(webp_path)


def test_responsive_image_with_avif_and_webp_companions(app):
    uploads = os.path.join(app.root_path, 'static', 'uploads')
    os.makedirs(uploads, exist_ok=True)
    for name in ('feat.jpg', 'feat.webp', 'feat.avif'):
        with open(os.path.join(uploads, name), 'wb') as f:
            f.write(b'x')
    try:
        html = _render_macro(app, jpeg_url='/static/uploads/feat.jpg')
        assert '<picture>' in html
        assert 'image/avif' in html
        assert 'feat.avif' in html
        assert 'image/webp' in html
        assert 'feat.webp' in html
        assert html.index('image/avif') < html.index('image/webp')
    finally:
        for name in ('feat.jpg', 'feat.webp', 'feat.avif'):
            os.remove(os.path.join(uploads, name))


def test_responsive_image_without_companion(app):
    uploads = os.path.join(app.root_path, 'static', 'uploads')
    os.makedirs(uploads, exist_ok=True)
    jpg_path = os.path.join(uploads, 'solo.jpg')
    with open(jpg_path, 'wb') as f:
        f.write(b'x')
    try:
        html = _render_macro(app, jpeg_url='/static/uploads/solo.jpg')
        assert '<img' in html
        assert '/static/uploads/solo.jpg' in html
        assert '<picture>' not in html
    finally:
        os.remove(jpg_path)


def test_responsive_image_external_url(app):
    html = _render_macro(app, jpeg_url='https://cdn.example/photo.jpg')
    assert '<img' in html
    assert 'https://cdn.example/photo.jpg' in html
    assert '<picture>' not in html
