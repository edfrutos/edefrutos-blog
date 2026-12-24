"""Imagen destacada en los envíos: lectura segura, subida, reutilización y avisos."""

from __future__ import annotations

import io
import json
from pathlib import Path

import pytest
from flask import Flask
from PIL import Image

from models.post import Post
from utils.destinations.fake import FakeHttpClient
from utils.destinations.featured_image import FeaturedImage, FeaturedImageError, load_featured_image
from utils.destinations.http import HttpRequestError
from utils.destinations.payload import PostPayload, remove_featured_image
from utils.destinations.wordpress import SendResult, WordPressClient

BASE = 'https://wp.example.com'
POSTS = f'{BASE}/wp-json/wp/v2/posts'
MEDIA = f'{BASE}/wp-json/wp/v2/media'
IMAGE = FeaturedImage(data=b'jpeg', slug='blog-abc', extension='jpg', mime_type='image/jpeg', alt_text='Título ñ')
FIND = f'{MEDIA}?slug=blog-abc'
UPLOAD = f'{MEDIA}?slug=blog-abc&title=T%C3%ADtulo+%C3%B1&alt_text=T%C3%ADtulo+%C3%B1'


# ── Lectura ──────────────────────────────────────────────────────────────────

@pytest.fixture()
def static_dir(app: Flask, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(app, 'root_path', str(tmp_path))
    (tmp_path / 'static' / 'uploads').mkdir(parents=True)
    return tmp_path / 'static'


def _post(url: str | None, content: str = 'x') -> Post:
    post = Post(title='T', content=content, slug='t', user_id=1)
    post.featured_image_url = url
    return post


def _jpeg() -> bytes:
    out = io.BytesIO()
    Image.new('RGB', (4, 4), 'red').save(out, 'JPEG')
    return out.getvalue()


def test_loads_manual_and_first_content_image(static_dir: Path) -> None:
    (static_dir / 'uploads' / 'a.jpg').write_bytes(_jpeg())
    manual = load_featured_image(_post('/static/uploads/a.jpg'))
    from_content = load_featured_image(_post(None, 'Hola ![x](/static/uploads/a.jpg)'))
    assert manual is not None and manual == from_content
    assert (manual.data, manual.mime_type, manual.extension, manual.alt_text) == (_jpeg(), 'image/jpeg', 'jpg', 'T')


def test_no_image(static_dir: Path) -> None:
    assert load_featured_image(_post(None)) is None


def test_external_image_is_not_downloaded(static_dir: Path) -> None:
    with pytest.raises(FeaturedImageError, match='otro sitio web'):
        load_featured_image(_post('https://cdn.example.com/a.jpg'))


def test_file_outside_static_is_rejected(static_dir: Path) -> None:
    (static_dir.parent / 'secreta.jpg').write_bytes(_jpeg())
    with pytest.raises(FeaturedImageError, match='No se ha podido leer'):
        load_featured_image(_post('/static/../secreta.jpg'))


def test_non_image_is_rejected(static_dir: Path) -> None:
    (static_dir / 'uploads' / 'a.jpg').write_text('SECRET_KEY=x')
    with pytest.raises(FeaturedImageError, match='No se ha podido leer'):
        load_featured_image(_post('/static/uploads/a.jpg'))


# ── Subida ───────────────────────────────────────────────────────────────────

def _site() -> FakeHttpClient:
    http = FakeHttpClient()
    http.add_json('GET', FIND, [])
    http.add_json('POST', UPLOAD, {'id': 77}, status=201)
    http.add_json('POST', POSTS, {'id': 42, 'link': f'{BASE}/?p=42', 'status': 'draft'}, status=201)
    http.add_json('POST', f'{POSTS}/42', {'id': 42, 'link': f'{BASE}/?p=42', 'status': 'draft'})
    return http


def _send(http: FakeHttpClient, image: FeaturedImage | None = IMAGE, remote_id: int | None = None) -> SendResult:
    payload = PostPayload(title='T', content_html='<p>x</p>', excerpt='', tags=[])
    return WordPressClient(http, BASE, 'editora', 'clave').send_post(
        payload, status='draft', remote_id=remote_id, featured_image=image,
    )


def _post_body(http: FakeHttpClient) -> dict[str, object]:
    body = http.requests[-1].body
    assert body is not None
    return json.loads(body)


def test_uploads_and_assigns() -> None:
    http = _site()
    result = _send(http)
    assert result.ok and result.warnings == []
    upload = next(r for r in http.requests if r.url == UPLOAD)
    assert upload.body == b'jpeg'
    assert upload.headers['Content-Type'] == 'image/jpeg'
    assert upload.headers['Content-Disposition'] == 'attachment; filename="blog-abc.jpg"'
    assert _post_body(http)['featured_media'] == 77


def test_resend_reuses_uploaded_image() -> None:
    http = _site()
    http.add_json('GET', FIND, [{'id': 77, 'slug': 'blog-abc'}])
    assert _send(http, remote_id=42).ok
    assert not any(r.url == UPLOAD for r in http.requests)
    assert _post_body(http)['featured_media'] == 77


def test_without_image_keeps_remote_one() -> None:
    http = _site()
    assert _send(http, image=None, remote_id=42).ok
    assert 'featured_media' not in _post_body(http)


def test_upload_failure_only_warns() -> None:
    http = _site()
    http.add_json('POST', UPLOAD, {'message': 'No tienes permisos.'}, status=403)
    result = _send(http)
    assert result.ok
    assert result.warnings == ['No se ha podido subir la imagen destacada: No tienes permisos.']
    assert 'featured_media' not in _post_body(http)

    http.add('POST', UPLOAD, HttpRequestError('timeout', 'El sitio no ha respondido a tiempo.'))
    result = _send(http)
    assert result.ok and 'no ha respondido' in result.warnings[0]


# ── No repetir la destacada en el texto ──────────────────────────────────────

URL = '/static/a.jpg'


@pytest.mark.parametrize(('html', 'expected'), [
    (f'<p><img alt="x" src="{URL}"></p>\n<p>Hola</p>', '<p>Hola</p>'),
    (f'<p><picture><source srcset="/static/a.avif"><img src="{URL}"></picture></p>\n<p>Hola</p>', '<p>Hola</p>'),
    (f'<p>Hola</p>\n<p><img src="{URL}"><br />\nPie</p>', '<p>Hola</p>\n<p>Pie</p>'),
    (f'<p>Antes <img src="{URL}"> después</p>', '<p>Antes  después</p>'),
    (f'<p><img src="{URL}"></p>\n<p><img src="{URL}"></p>', f'<p><img src="{URL}"></p>'),
    (f'<p><img src="/static/b.jpg"></p>\n<p><img src="{URL}"></p>', None),
    (f'<p><a href="/x"><img src="{URL}"></a></p>', None),
    ('<p>Sin imágenes</p>', None),
])
def test_remove_featured_image(html: str, expected: str | None) -> None:
    assert remove_featured_image(html, URL) == expected


def test_remove_featured_image_without_featured() -> None:
    assert remove_featured_image(f'<img src="{URL}">', None) is None


def _content_sent(http: FakeHttpClient, *, omit: bool) -> object:
    payload = PostPayload(title='T', content_html='completo', excerpt='', tags=[], content_without_featured='sin')
    result = WordPressClient(http, BASE, 'editora', 'clave').send_post(
        payload, status='draft', remote_id=None, featured_image=IMAGE, omit_repeated_image=omit)
    assert result.ok
    return _post_body(http)['content']


def test_repeated_image_is_omitted_only_on_request() -> None:
    assert _content_sent(_site(), omit=True) == 'sin'
    assert _content_sent(_site(), omit=False) == 'completo'


def test_text_keeps_image_when_upload_fails() -> None:
    """Si la destacada no llega al destino, quitarla del texto la perdería."""
    http = _site()
    http.add('POST', UPLOAD, HttpRequestError('timeout', 'El sitio no ha respondido a tiempo.'))
    assert _content_sent(http, omit=True) == 'completo'
