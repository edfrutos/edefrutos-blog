"""Tests unitarios del pipeline Open Graph."""

from __future__ import annotations

import io
import os

from PIL import Image

from models import db
from models.post import Post
from utils.og_image import (
    generate_og_jpeg_bytes,
    og_url_for_jpeg,
    sync_post_og_image,
)


def _jpeg_bytes(width: int = 1600, height: int = 900) -> bytes:
    img = Image.new('RGB', (width, height), color=(40, 80, 120))
    buf = io.BytesIO()
    img.save(buf, format='JPEG')
    return buf.getvalue()


def test_generate_og_jpeg_bytes_dimensions():
    result = generate_og_jpeg_bytes(_jpeg_bytes())
    with Image.open(io.BytesIO(result)) as img:
        assert img.size == (1200, 630)


def test_og_url_returns_none_without_companion(app):
    with app.app_context():
        uploads = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(uploads, exist_ok=True)
        path = os.path.join(uploads, 'solo.jpg')
        with open(path, 'wb') as handle:
            handle.write(b'x')
        assert og_url_for_jpeg('uploads/solo.jpg') is None


def test_og_url_returns_url_when_companion_exists(app):
    with app.app_context():
        uploads = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(uploads, exist_ok=True)
        with open(os.path.join(uploads, 'pair.jpg'), 'wb') as handle:
            handle.write(b'x')
        with open(os.path.join(uploads, 'pair.og.jpg'), 'wb') as handle:
            handle.write(b'y')
        url = og_url_for_jpeg('uploads/pair.jpg')
        assert url is not None
        assert 'pair.og.jpg' in url
        assert url.startswith('/static/')


def test_sync_post_og_image_writes_companion(app, admin_user, db_session):
    with app.app_context():
        uploads = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(uploads, exist_ok=True)
        jpg_path = os.path.join(uploads, 'sync-demo.jpg')
        with open(jpg_path, 'wb') as handle:
            handle.write(_jpeg_bytes())

        post = Post(
            title='Sync OG',
            content='![hero](/static/uploads/sync-demo.jpg)',
            slug='sync-og-demo',
            user_id=admin_user,
        )
        db.session.add(post)
        db.session.commit()

        sync_post_og_image(post)

        og_path = os.path.join(uploads, 'sync-demo.og.jpg')
        assert os.path.isfile(og_path)
        with Image.open(og_path) as img:
            assert img.size == (1200, 630)
