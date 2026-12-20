"""Integración: favicon, iconos y manifiesto de la app instalable."""

from __future__ import annotations

import io
import re

from PIL import Image

from utils.site_settings import SiteIdentity, save_site_identity


def test_favicon_at_root(client):
    response = client.get('/favicon.ico')
    assert response.status_code == 200
    with Image.open(io.BytesIO(response.data)) as icon:
        assert {(16, 16), (32, 32), (48, 48)} <= icon.info['sizes']


def test_every_icon_linked_from_the_page_exists(client):
    html = client.get('/blog').get_data(as_text=True)
    links = re.findall(r'<link rel="(?:icon|apple-touch-icon|manifest)" href="([^"]+)"', html)
    links += re.findall(r'<img class="brand-mark" src="([^"]+)"', html)
    assert len(links) == 5
    for url in links:
        assert client.get(url).status_code == 200, url


def test_manifest_uses_saved_name_and_real_icon_sizes(app, client):
    with app.app_context():
        save_site_identity(SiteIdentity(name='Verde en casa'))
    response = client.get('/site.webmanifest')
    manifest = response.get_json()
    assert response.mimetype == 'application/manifest+json'
    assert manifest['name'] == 'Verde en casa'
    assert client.get(manifest['start_url']).status_code == 200
    for icon in manifest['icons']:
        with Image.open(io.BytesIO(client.get(icon['src']).data)) as image:
            assert f'{image.width}x{image.height}' == icon['sizes']
