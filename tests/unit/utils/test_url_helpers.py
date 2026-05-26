"""Tests unitarios de normalize_site_url y absolute_url."""

from __future__ import annotations

from utils.url_helpers import absolute_url, normalize_site_url


def test_normalize_site_url_strips_trailing_slash():
    assert normalize_site_url('https://blog.example.com/') == 'https://blog.example.com'
    assert normalize_site_url('  https://blog.example.com/  ') == 'https://blog.example.com'


def test_normalize_site_url_preserves_pathless_base():
    assert normalize_site_url('http://localhost:5003') == 'http://localhost:5003'


def test_absolute_url_joins_site_url_and_path(app):
    with app.app_context():
        assert absolute_url('/blog/mi-post') == 'https://test.example.com/blog/mi-post'


def test_absolute_url_adds_leading_slash(app):
    with app.app_context():
        assert absolute_url('static/og-default.jpg') == (
            'https://test.example.com/static/og-default.jpg'
        )


def test_absolute_url_avoids_double_slash(app):
    with app.app_context():
        assert absolute_url('/contacto') == 'https://test.example.com/contacto'


def test_absolute_url_returns_already_absolute_unchanged(app):
    with app.app_context():
        external = 'https://cdn.example.com/image.jpg'
        assert absolute_url(external) == external


def test_absolute_url_empty_path_returns_site_root(app):
    with app.app_context():
        assert absolute_url('') == 'https://test.example.com'
        assert absolute_url('   ') == 'https://test.example.com'


def test_absolute_url_uses_dev_default_when_site_url_missing(app, monkeypatch):
    monkeypatch.delitem(app.config, 'SITE_URL', raising=False)
    with app.app_context():
        assert absolute_url('/health') == 'http://localhost:5003/health'
