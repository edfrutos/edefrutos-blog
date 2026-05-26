"""Tests unitarios de robots.txt."""

from __future__ import annotations

from utils.robots import render_robots_txt


def test_render_robots_txt_includes_sitemap(app):
    with app.app_context():
        body = render_robots_txt()

    assert 'Sitemap: https://test.example.com/sitemap.xml' in body
    assert 'User-agent: *' in body
    assert 'Allow: /' in body
    assert 'Disallow: /admin/' in body
    assert 'Disallow: /auth/' in body


def test_render_robots_txt_ends_with_blank_line(app):
    with app.app_context():
        body = render_robots_txt()

    assert body.endswith('\n')
