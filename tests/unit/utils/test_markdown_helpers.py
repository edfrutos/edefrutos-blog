"""Tests unitarios de markdown_helpers."""

from __future__ import annotations

import os

import pytest

from utils.markdown_helpers import (
    extract_first_markdown_image_url,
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
