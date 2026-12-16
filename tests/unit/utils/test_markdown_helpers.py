"""Tests unitarios de markdown_helpers."""

from __future__ import annotations

import os

import pytest

from utils.markdown_helpers import (
    extract_first_markdown_image_url,
    render_post_markdown,
    resolve_public_media_url,
    rewrite_markdown_image_urls,
)


@pytest.mark.parametrize(
    'content,expected',
    [
        (None, None),
        ('', None),
        ('   ', None),
        ('Texto sin imagen', None),
        ('![alt](https://cdn.example/img.jpg)', 'https://cdn.example/img.jpg'),
        ('## T\n\n![x](sample.jpg){.center}', 'sample.jpg'),
        ('![alt]()', None),
    ],
)
def test_extract_first_markdown_image_url(content, expected):
    assert extract_first_markdown_image_url(content) == expected


def test_resolve_public_media_url_missing_file(app):
    with app.app_context():
        assert resolve_public_media_url('no-existe.jpg') is None


def test_resolve_public_media_url_uploads_basename(app, tmp_path):
    with app.app_context():
        uploads = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(uploads, exist_ok=True)
        path = os.path.join(uploads, 'demo.jpg')
        with open(path, 'wb') as f:
            f.write(b'x')
        assert resolve_public_media_url('demo.jpg') == '/static/uploads/demo.jpg'


def test_rewrite_markdown_image_urls_drops_missing(app):
    with app.app_context():
        html = '<p><img src="missing.jpg" alt="x"></p>'
        assert 'missing.jpg' not in rewrite_markdown_image_urls(html)


def test_rewrite_markdown_image_urls_emits_picture(app):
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
            html = '<p><img src="uploads/pair.jpg" alt="demo" class="center"></p>'
            result = rewrite_markdown_image_urls(html)
            assert '<picture>' in result
            assert 'type="image/webp"' in result
            assert 'pair.webp' in result
            assert 'alt="demo"' in result
            assert 'class="center"' in result
        finally:
            os.remove(jpg_path)
            os.remove(webp_path)


def test_rewrite_markdown_image_urls_emits_avif_and_webp(app):
    with app.app_context():
        uploads = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(uploads, exist_ok=True)
        for name in ('pair.jpg', 'pair.webp', 'pair.avif'):
            with open(os.path.join(uploads, name), 'wb') as f:
                f.write(b'x')
        try:
            html = '<p><img src="uploads/pair.jpg" alt="demo" class="center"></p>'
            result = rewrite_markdown_image_urls(html)
            assert '<picture>' in result
            assert 'type="image/avif"' in result
            assert 'pair.avif' in result
            assert 'type="image/webp"' in result
            assert 'pair.webp' in result
            assert result.index('image/avif') < result.index('image/webp')
        finally:
            for name in ('pair.jpg', 'pair.webp', 'pair.avif'):
                os.remove(os.path.join(uploads, name))


def test_rewrite_markdown_image_urls_img_only_without_companion(app):
    with app.app_context():
        uploads = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(uploads, exist_ok=True)
        jpg_path = os.path.join(uploads, 'old.jpg')
        with open(jpg_path, 'wb') as f:
            f.write(b'x')
        try:
            html = '<p><img src="uploads/old.jpg" alt="legacy"></p>'
            result = rewrite_markdown_image_urls(html)
            assert '<img' in result
            assert '/static/uploads/old.jpg' in result
            assert '<picture>' not in result
        finally:
            os.remove(jpg_path)


def test_rewrite_markdown_image_urls_external_stays_img(app):
    with app.app_context():
        html = '<p><img src="https://cdn.example/x.jpg" alt="remote"></p>'
        result = rewrite_markdown_image_urls(html)
        assert '<img' in result
        assert 'https://cdn.example/x.jpg' in result
        assert '<picture>' not in result


def test_render_post_markdown_img_attrs_without_stray_slash(app):
    """El "/" de cierre que emite Markdown no debe quedar entre los atributos."""
    with app.app_context():
        html = render_post_markdown('![remota](https://cdn.example/x.jpg){.full}')
        assert '<img alt="remota" class="full" src="https://cdn.example/x.jpg">' in html
