"""Envío a WordPress: payload, creación, actualización, etiquetas y errores (SEND-02..04)."""

from __future__ import annotations

import json
from typing import Any

import pytest
from flask import Flask

from utils.destinations.fake import FakeHttpClient
from utils.destinations.http import HttpRequestError, HttpResponse
from utils.destinations.payload import PostPayload, absolutize_urls, build_post_payload
from utils.destinations.wordpress import WordPressClient

BASE = 'https://wp.example.com'
POSTS = f'{BASE}/wp-json/wp/v2/posts'
TAGS = f'{BASE}/wp-json/wp/v2/tags'
PAYLOAD = PostPayload(title='Título', content_html='<p>Hola</p>', excerpt='Resumen', tags=['flask', 'nueva'])


def _client(http: FakeHttpClient) -> WordPressClient:
    return WordPressClient(http, BASE, 'editora', 'clave app')


def _body(http: FakeHttpClient, method: str, url: str) -> dict[str, Any]:
    request = next(r for r in http.requests if r.method == method and r.url == url)
    assert request.body is not None
    assert request.headers['Content-Type'].startswith('application/json')
    return json.loads(request.body)


def _site(*, existing_tags: list[dict[str, Any]] | None = None) -> FakeHttpClient:
    http = FakeHttpClient()
    http.add_json('GET', f'{TAGS}?search=flask&per_page=100', existing_tags if existing_tags is not None else [
        {'id': 7, 'name': 'Flask'}, {'id': 8, 'name': 'flask-login'},
    ])
    http.add_json('GET', f'{TAGS}?search=nueva&per_page=100', [])
    http.add_json('POST', TAGS, {'id': 9, 'name': 'nueva'}, status=201)
    http.add_json('POST', POSTS, {'id': 42, 'link': f'{BASE}/?p=42', 'status': 'draft'}, status=201)
    return http


# ── Payload ──────────────────────────────────────────────────────────────────

def test_absolutize_urls_only_touches_relative_paths() -> None:
    html = ('<img src="/static/uploads/a.jpg"><source srcset="/static/uploads/a.webp">'
            '<a href="/post/x">x</a><a href="//cdn.example.com/y">y</a><a href="https://o.example/z">z</a>'
            '<a href="#nota">n</a>')
    result = absolutize_urls(html, lambda path: f'https://blog.example.com{path}')
    assert 'src="https://blog.example.com/static/uploads/a.jpg"' in result
    assert 'srcset="https://blog.example.com/static/uploads/a.webp"' in result
    assert 'href="https://blog.example.com/post/x"' in result
    assert 'href="//cdn.example.com/y"' in result
    assert 'href="https://o.example/z"' in result
    assert 'href="#nota"' in result


def test_build_post_payload_uses_blog_pipeline(app: Flask) -> None:
    from models.post import Post

    post = Post(title='T', content='# Hola\n\nTexto con [enlace](/blog) y `código`.', slug='t', user_id=1,
                tags='flask, gunicorn')
    with app.test_request_context():
        payload = build_post_payload(post)
    assert '<h1>Hola</h1>' in payload.content_html
    assert 'href="https://test.example.com/blog"' in payload.content_html
    assert '<code>código</code>' in payload.content_html
    assert payload.excerpt.startswith('Hola Texto con enlace')
    assert payload.tags == ['flask', 'gunicorn']


def test_build_post_payload_prefers_summary(app: Flask) -> None:
    from models.post import Post

    post = Post(title='T', content='Cuerpo', slug='t2', user_id=1, summary='  Resumen propio  ')
    with app.test_request_context():
        assert build_post_payload(post).excerpt == 'Resumen propio'


# ── Crear y actualizar ───────────────────────────────────────────────────────

def test_send_creates_post_with_destination_status_and_tag_ids() -> None:
    http = _site()
    result = _client(http).send_post(PAYLOAD, status='draft', remote_id=None)

    assert result.ok and result.action == 'created'
    assert (result.remote_id, result.remote_url, result.remote_status) == (42, f'{BASE}/?p=42', 'draft')
    body = _body(http, 'POST', POSTS)
    assert body == {'title': 'Título', 'content': '<p>Hola</p>', 'excerpt': 'Resumen', 'tags': [7, 9], 'status': 'draft'}
    assert _body(http, 'POST', TAGS) == {'name': 'nueva'}
    assert result.warnings == []


def test_resend_updates_same_remote_post_without_status() -> None:
    http = _site()
    http.add_json('POST', f'{POSTS}/42', {'id': 42, 'link': f'{BASE}/hola/', 'status': 'publish'})

    result = _client(http).send_post(PAYLOAD, status='draft', remote_id=42)

    assert result.ok and result.action == 'updated' and result.remote_id == 42
    assert 'status' not in _body(http, 'POST', f'{POSTS}/42')
    assert not any(r.method == 'POST' and r.url == POSTS for r in http.requests)


@pytest.mark.parametrize('gone', [404, 410])
def test_resend_when_remote_post_is_gone_creates_new(gone: int) -> None:
    http = _site()
    http.add_json('POST', f'{POSTS}/42', {'code': 'rest_post_invalid_id'}, status=gone)

    result = _client(http).send_post(PAYLOAD, status='publish', remote_id=42)

    assert result.ok and result.action == 'created'
    assert _body(http, 'POST', POSTS)['status'] == 'publish'
    assert result.warnings == ['La entrada remota #42 ya no existía; se ha creado una nueva.']


# ── Etiquetas ────────────────────────────────────────────────────────────────

def test_tag_term_exists_uses_existing_id() -> None:
    http = _site(existing_tags=[])
    http.add_json('GET', f'{TAGS}?search=flask&per_page=100', [])
    http.add_json('POST', TAGS, {'code': 'term_exists', 'data': {'status': 400, 'term_id': 15}}, status=400)
    result = _client(http).send_post(_payload_with_tag('flask'), status='draft', remote_id=None)
    assert _body(http, 'POST', POSTS)['tags'] == [15]
    assert result.ok


def test_tag_creation_forbidden_is_a_warning_not_a_failure() -> None:
    http = _site()
    http.add_json('POST', TAGS, {'code': 'rest_cannot_create'}, status=403)
    result = _client(http).send_post(PAYLOAD, status='draft', remote_id=None)
    assert result.ok
    assert _body(http, 'POST', POSTS)['tags'] == [7]
    assert result.warnings and 'nueva' in result.warnings[0]


def _payload_with_tag(tag: str) -> PostPayload:
    return PostPayload(title='T', content_html='<p>x</p>', excerpt='', tags=[tag])


# ── Errores (SEND-04) ────────────────────────────────────────────────────────

@pytest.mark.parametrize(('status', 'code'), [
    (401, 'invalid_credentials'), (403, 'forbidden'), (500, 'server_error'), (503, 'server_error'),
    (404, 'not_found'), (418, 'unexpected'),
])
def test_send_http_errors(status: int, code: str) -> None:
    http = _site()
    http.add_json('POST', POSTS, {'code': 'x', 'message': 'm'}, status=status)
    result = _client(http).send_post(PAYLOAD, status='draft', remote_id=None)
    assert not result.ok and result.code == code and result.remote_id is None
    assert result.message


def test_send_rejected_shows_plain_remote_message() -> None:
    http = _site()
    http.add_json('POST', POSTS, {'code': 'rest_invalid_param',
                                  'message': 'Parámetro <script>alert(1)</script> no válido: &laquo;status&raquo;'},
                  status=400)
    result = _client(http).send_post(PAYLOAD, status='draft', remote_id=None)
    assert result.code == 'rejected'
    assert '<script>' not in result.message
    assert '«status»' in result.message


def test_send_timeout_is_unreachable() -> None:
    http = _site()
    http.add('POST', POSTS, HttpRequestError('timeout', 'El sitio no ha respondido a tiempo.'))
    result = _client(http).send_post(PAYLOAD, status='draft', remote_id=None)
    assert result.code == 'unreachable' and 'no ha respondido' in result.message


def test_unsafe_remote_link_is_dropped() -> None:
    http = _site()
    http.add_json('POST', POSTS, {'id': 5, 'link': 'javascript:alert(1)', 'status': 'draft'}, status=201)
    result = _client(http).send_post(PAYLOAD, status='draft', remote_id=None)
    assert result.ok and result.remote_url is None


def test_created_without_id_is_unexpected() -> None:
    http = _site()
    http.add('POST', POSTS, HttpResponse(status=201, body=b'<html>ok</html>'))
    assert _client(http).send_post(PAYLOAD, status='draft', remote_id=None).code == 'unexpected'
