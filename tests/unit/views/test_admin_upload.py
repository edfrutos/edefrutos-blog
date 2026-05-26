"""Tests unitarios de upload de imágenes en admin."""

from __future__ import annotations

import io
import json

from PIL import Image

from tests.conftest import ADMIN_PASSWORD, ADMIN_USERNAME
from tests.unit.conftest import requires_avif


def _login(client) -> None:
    client.post(
        '/auth/login',
        data={'username': ADMIN_USERNAME, 'password': ADMIN_PASSWORD},
        follow_redirects=True,
    )


def _jpeg_bytes() -> io.BytesIO:
    img = Image.new('RGB', (200, 150), color=(100, 120, 140))
    buf = io.BytesIO()
    img.save(buf, format='JPEG')
    buf.seek(0)
    return buf


def test_upload_image_writes_jpg_and_webp(app, tmp_path, monkeypatch):
    monkeypatch.setitem(app.config, 'UPLOAD_FOLDER', str(tmp_path))
    client = app.test_client()
    _login(client)

    r = client.post(
        '/admin/upload-image',
        data={'image': (_jpeg_bytes(), 'sample.jpg')},
        content_type='multipart/form-data',
    )

    assert r.status_code == 200
    files = list(tmp_path.iterdir())
    jpg_files = [f for f in files if f.suffix == '.jpg' and not f.name.endswith('.og.jpg')]
    webp_files = [f for f in files if f.suffix == '.webp']
    assert len(jpg_files) == 1
    assert len(webp_files) == 1
    og_files = [f for f in files if f.name.endswith('.og.jpg')]
    assert len(og_files) == 1
    assert jpg_files[0].stem == webp_files[0].stem == og_files[0].name.replace('.og.jpg', '')
    assert len(jpg_files[0].stem) == 32


def test_upload_image_response_jpeg_url_only(app, tmp_path, monkeypatch):
    monkeypatch.setitem(app.config, 'UPLOAD_FOLDER', str(tmp_path))
    client = app.test_client()
    _login(client)

    r = client.post(
        '/admin/upload-image',
        data={'image': (_jpeg_bytes(), 'sample.jpg')},
        content_type='multipart/form-data',
    )

    assert r.status_code == 200
    resp = json.loads(r.data)
    file_path = resp['data']['filePath']
    assert file_path.endswith('.jpg')
    assert not file_path.endswith('.webp')


@requires_avif
def test_upload_image_writes_avif_when_available(app, tmp_path, monkeypatch):
    monkeypatch.setitem(app.config, 'UPLOAD_FOLDER', str(tmp_path))
    client = app.test_client()
    _login(client)

    r = client.post(
        '/admin/upload-image',
        data={'image': (_jpeg_bytes(), 'sample.jpg')},
        content_type='multipart/form-data',
    )

    assert r.status_code == 200
    jpg_files = [
        f for f in tmp_path.iterdir()
        if f.suffix == '.jpg' and not f.name.endswith('.og.jpg')
    ]
    avif_files = [f for f in tmp_path.iterdir() if f.suffix == '.avif']
    assert avif_files[0].stem == jpg_files[0].stem


def test_upload_image_invalid_returns_400(app, tmp_path, monkeypatch):
    monkeypatch.setitem(app.config, 'UPLOAD_FOLDER', str(tmp_path))
    client = app.test_client()
    _login(client)

    r = client.post(
        '/admin/upload-image',
        data={'image': (io.BytesIO(b'not-an-image'), 'bad.jpg')},
        content_type='multipart/form-data',
    )

    assert r.status_code == 400
    assert list(tmp_path.iterdir()) == []
