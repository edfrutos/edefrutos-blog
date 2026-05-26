"""Generación de robots.txt para crawlers."""
from __future__ import annotations

from flask import url_for

from utils.url_helpers import absolute_url


def render_robots_txt() -> str:
    """Devuelve robots.txt con reglas por defecto y enlace al sitemap."""
    sitemap_url = absolute_url(url_for('main.sitemap'))
    lines = [
        'User-agent: *',
        'Allow: /',
        'Disallow: /admin/',
        'Disallow: /auth/',
        f'Sitemap: {sitemap_url}',
        '',
    ]
    return '\n'.join(lines)
