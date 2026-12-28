"""Integración: enviar una entrada revisada a un destino (SEND-01..04) con WordPress simulado."""

from __future__ import annotations

import json
from collections.abc import Generator
from datetime import datetime, timedelta

import pytest
from cryptography.fernet import Fernet
from flask import Flask
from flask.testing import FlaskClient

from app import create_app
from models import db
from models.destination import Destination
from models.post import Post
from models.post_send import PostSend
from models.user import User
from tests.conftest import ADMIN_PASSWORD, ADMIN_USERNAME
from tests.integration.conftest import extract_csrf_token
from utils.destinations.app import get_cipher_status, init_destinations, set_http_client
from utils.destinations.fake import FakeHttpClient
from utils.destinations.featured_image import load_featured_image
from utils.destinations.http import HttpRequestError
from utils.destinations.sync import SendState, outdated_message

BASE = 'https://wp.example.com'
POSTS = f'{BASE}/wp-json/wp/v2/posts'
SECRET = 'Wp7x Ab3c De4f Gh5i Jk6l Mn8o'


def _make_app(*, csrf: bool = False, key: str | None = None) -> Flask:
    application = create_app('testing')
    application.config.update(
        WTF_CSRF_ENABLED=csrf,
        DESTINATION_SECRET_KEY=key if key is not None else Fernet.generate_key().decode(),
    )
    init_destinations(application)
    return application


def _login(client: FlaskClient, username: str = ADMIN_USERNAME, password: str = ADMIN_PASSWORD) -> None:
    assert client.post('/auth/login', data={'username': username, 'password': password}).status_code == 302


def _wordpress() -> FakeHttpClient:
    http = FakeHttpClient()
    http.add_json('GET', f'{BASE}/wp-json/wp/v2/tags?search=flask&per_page=100', [{'id': 3, 'name': 'flask'}])
    http.add_json('POST', POSTS, {'id': 42, 'link': f'{BASE}/?p=42', 'status': 'draft'}, status=201)
    http.add_json('POST', f'{POSTS}/42', {'id': 42, 'link': f'{BASE}/hola/', 'status': 'publish'})
    return http


@pytest.fixture()
def send_app() -> Generator[Flask, None, None]:
    yield _make_app()


@pytest.fixture()
def ids(send_app: Flask) -> tuple[int, int]:
    """(post_id, destination_id): entrada con imagen y enlace internos y un destino activo."""
    with send_app.app_context():
        admin = db.session.query(User).filter_by(username=ADMIN_USERNAME).one()
        post = Post(title='Para enviar', content='Texto con [enlace](/blog).', slug='para-enviar',
                    user_id=admin.id, tags='flask', summary='Resumen')
        cipher = get_cipher_status().cipher
        assert cipher is not None
        destination = Destination(name='WP', base_url=BASE, username='editora',
                                  credential_encrypted=cipher.encrypt(SECRET))
        db.session.add_all([post, destination])
        db.session.commit()
        return post.id, destination.id


@pytest.fixture()
def admin(send_app: Flask) -> FlaskClient:
    client = send_app.test_client()
    _login(client)
    return client


def _send(admin: FlaskClient, post_id: int, destination_id: int, **extra: str):
    return admin.post(f'/admin/post/{post_id}/send',
                      data={'destination_id': str(destination_id), 'reviewed': 'on', **extra},
                      follow_redirects=True)


def _sends(send_app: Flask, post_id: int) -> list[PostSend]:
    with send_app.app_context():
        rows = db.session.query(PostSend).filter_by(post_id=post_id).order_by(PostSend.id).all()
        for row in rows:
            db.session.expunge(row)
        return rows


# ── Página y envío ───────────────────────────────────────────────────────────

def test_send_page_shows_summary_and_destination(admin: FlaskClient, ids: tuple[int, int]) -> None:
    post_id, _ = ids
    html = admin.get(f'/admin/post/{post_id}/send').get_data(as_text=True)
    assert 'Para enviar' in html and 'Resumen' in html and 'flask' in html
    assert 'se creará como «borrador (recomendado)»' in html
    assert 'name="reviewed" required' in html
    assert SECRET not in html
    assert 'Esta entrada aún no se ha enviado' in html


def test_first_send_creates_remote_draft_and_records_it(send_app: Flask, admin: FlaskClient, ids: tuple[int, int]) -> None:
    post_id, destination_id = ids
    http = _wordpress()
    set_http_client(send_app, http)

    html = _send(admin, post_id, destination_id).get_data(as_text=True)

    assert 'WP: Entrada creada en el destino (#42).' in html
    create = next(r for r in http.requests if r.method == 'POST' and r.url == POSTS)
    assert create.body is not None
    body = create.body.decode()
    assert '"status": "draft"' in body
    assert 'href=\\"https://test.example.com/blog\\"' in body  # enlaces internos absolutos
    assert '"tags": [3]' in body
    [send] = _sends(send_app, post_id)
    assert (send.status, send.action, send.remote_id, send.remote_url) == ('ok', 'created', 42, f'{BASE}/?p=42')
    assert send.sent_by == ADMIN_USERNAME
    assert f'href="{BASE}/?p=42"' in html


def test_resend_updates_same_remote_post(send_app: Flask, admin: FlaskClient, ids: tuple[int, int]) -> None:
    post_id, destination_id = ids
    http = _wordpress()
    set_http_client(send_app, http)
    _send(admin, post_id, destination_id)

    page = admin.get(f'/admin/post/{post_id}/send').get_data(as_text=True)
    assert 'se actualizará la entrada remota #42' in page
    html = _send(admin, post_id, destination_id).get_data(as_text=True)

    assert 'Entrada actualizada en el destino (#42).' in html
    assert [r.url for r in http.requests if r.method == 'POST' and r.url.startswith(POSTS)] == [POSTS, f'{POSTS}/42']
    assert [(s.action, s.remote_id) for s in _sends(send_app, post_id)] == [('created', 42), ('updated', 42)]


def test_error_is_recorded_and_cms_keeps_working(send_app: Flask, admin: FlaskClient, ids: tuple[int, int]) -> None:
    post_id, destination_id = ids
    http = _wordpress()
    http.add('POST', POSTS, HttpRequestError('timeout', 'El sitio no ha respondido a tiempo.'))
    set_http_client(send_app, http)

    response = _send(admin, post_id, destination_id)

    assert response.status_code == 200
    assert 'El sitio no ha respondido a tiempo.' in response.get_data(as_text=True)
    [send] = _sends(send_app, post_id)
    assert (send.status, send.code, send.remote_id) == ('error', 'unreachable', None)
    assert admin.get('/admin/').status_code == 200


def test_failed_send_does_not_break_later_update(send_app: Flask, admin: FlaskClient, ids: tuple[int, int]) -> None:
    """Un error tras un envío correcto no hace olvidar el ID remoto."""
    post_id, destination_id = ids
    http = _wordpress()
    set_http_client(send_app, http)
    _send(admin, post_id, destination_id)
    http.add('POST', f'{POSTS}/42', HttpRequestError('network', 'No se ha podido conectar con el sitio.'))
    _send(admin, post_id, destination_id)
    http.add_json('POST', f'{POSTS}/42', {'id': 42, 'link': f'{BASE}/hola/', 'status': 'draft'})
    _send(admin, post_id, destination_id)
    assert [(s.status, s.remote_id) for s in _sends(send_app, post_id)] == [('ok', 42), ('error', None), ('ok', 42)]


def test_remote_error_message_is_escaped(send_app: Flask, admin: FlaskClient, ids: tuple[int, int]) -> None:
    post_id, destination_id = ids
    http = _wordpress()
    http.add_json('POST', POSTS, {'code': 'x', 'message': 'Malo &lt;img src=x onerror=alert(1)&gt;'}, status=400)
    set_http_client(send_app, http)
    html = _send(admin, post_id, destination_id).get_data(as_text=True)
    assert '<img src=x onerror' not in html
    assert '&lt;img src=x onerror=alert(1)&gt;' in html


# ── Validaciones ─────────────────────────────────────────────────────────────

def test_review_confirmation_required(send_app: Flask, admin: FlaskClient, ids: tuple[int, int]) -> None:
    post_id, destination_id = ids
    http = _wordpress()
    set_http_client(send_app, http)
    html = admin.post(f'/admin/post/{post_id}/send', data={'destination_id': str(destination_id)},
                      follow_redirects=True).get_data(as_text=True)
    assert 'Confirma que has revisado la entrada' in html
    assert http.requests == [] and _sends(send_app, post_id) == []


def test_inactive_or_unknown_destination_rejected(send_app: Flask, admin: FlaskClient, ids: tuple[int, int]) -> None:
    post_id, destination_id = ids
    http = _wordpress()
    set_http_client(send_app, http)
    with send_app.app_context():
        destination = db.session.get(Destination, destination_id)
        assert destination is not None
        destination.is_active = False
        db.session.commit()
    for target in (destination_id, 999):
        html = _send(admin, post_id, target).get_data(as_text=True)
        assert 'no existe o está inactivo' in html
    assert http.requests == []
    assert 'No hay destinos activos' in admin.get(f'/admin/post/{post_id}/send').get_data(as_text=True)


def test_deleting_post_or_destination_removes_history(send_app: Flask, admin: FlaskClient, ids: tuple[int, int]) -> None:
    post_id, destination_id = ids
    set_http_client(send_app, _wordpress())
    _send(admin, post_id, destination_id)
    admin.post(f'/admin/destinations/{destination_id}/delete')
    assert _sends(send_app, post_id) == []

    with send_app.app_context():
        cipher = get_cipher_status().cipher
        assert cipher is not None
        destination = Destination(name='WP2', base_url=BASE, username='e', credential_encrypted=cipher.encrypt('x'))
        db.session.add(destination)
        db.session.commit()
        new_id = destination.id
    _send(admin, post_id, new_id)
    assert len(_sends(send_app, post_id)) == 1
    admin.post(f'/admin/post/{post_id}/delete')
    with send_app.app_context():
        assert db.session.query(PostSend).count() == 0


# ── Acceso, CSRF y clave ─────────────────────────────────────────────────────

def test_without_key_nothing_is_sent() -> None:
    application = _make_app(key='')
    client = application.test_client()
    _login(client)
    with application.app_context():
        admin_user = db.session.query(User).filter_by(username=ADMIN_USERNAME).one()
        post = Post(title='X', content='Y', slug='x-sin-clave', user_id=admin_user.id)
        db.session.add(post)
        db.session.commit()
        post_id = post.id
    html = client.post(f'/admin/post/{post_id}/send', data={'destination_id': '1', 'reviewed': 'on'},
                       follow_redirects=True).get_data(as_text=True)
    assert 'falta DESTINATION_SECRET_KEY' in html


def test_non_admin_forbidden(send_app: Flask, ids: tuple[int, int]) -> None:
    post_id, destination_id = ids
    with send_app.app_context():
        user = User.create_user('lectora2', 'lectora2@example.com', 'Segura123!')
        user.is_approved = True
        user.is_active = True
        db.session.add(user)
        db.session.commit()
    client = send_app.test_client()
    _login(client, 'lectora2', 'Segura123!')
    assert client.get(f'/admin/post/{post_id}/send').status_code == 403
    assert client.post(f'/admin/post/{post_id}/send',
                       data={'destination_id': str(destination_id), 'reviewed': 'on'}).status_code == 403


def test_csrf_required() -> None:
    application = _make_app(csrf=True)
    client = application.test_client()
    token = extract_csrf_token(client.get('/auth/login').get_data(as_text=True))
    client.post('/auth/login', data={'username': ADMIN_USERNAME, 'password': ADMIN_PASSWORD, 'csrf_token': token})
    with application.app_context():
        admin_user = db.session.query(User).filter_by(username=ADMIN_USERNAME).one()
        post = Post(title='X', content='Y', slug='x-csrf', user_id=admin_user.id)
        db.session.add(post)
        db.session.commit()
        post_id = post.id
    assert client.post(f'/admin/post/{post_id}/send', data={'destination_id': '1', 'reviewed': 'on'}).status_code == 400


def test_links_to_send_page(admin: FlaskClient, ids: tuple[int, int]) -> None:
    post_id, _ = ids
    assert f'href="/admin/post/{post_id}/send"' in admin.get('/admin/').get_data(as_text=True)
    assert f'href="/admin/post/{post_id}/send"' in admin.get(f'/admin/post/{post_id}/edit').get_data(as_text=True)


# ── Imagen destacada ─────────────────────────────────────────────────────────

def test_external_featured_image_is_warned_in_history(
    send_app: Flask, admin: FlaskClient, ids: tuple[int, int]
) -> None:
    post_id, destination_id = ids
    set_http_client(send_app, _wordpress())
    with send_app.app_context():
        post = db.session.get(Post, post_id)
        assert post is not None
        post.featured_image_url = 'https://cdn.example.com/a.jpg'
        db.session.commit()
    assert 'asígnala a mano' in admin.get(f'/admin/post/{post_id}/send').get_data(as_text=True)
    _send(admin, post_id, destination_id)
    [send] = _sends(send_app, post_id)
    assert send.ok and 'La imagen destacada está en otro sitio web' in send.message


def test_local_featured_image_is_uploaded(send_app: Flask, admin: FlaskClient, ids: tuple[int, int]) -> None:
    post_id, destination_id = ids
    http = _wordpress()
    set_http_client(send_app, http)
    with send_app.app_context():
        post = db.session.get(Post, post_id)
        assert post is not None
        post.featured_image_url = '/static/images/apple-touch-icon.png'
        assert post.featured_image_url, 'la imagen de prueba debe existir en static/'
        db.session.commit()
    _send(admin, post_id, destination_id)
    upload = next(r for r in http.requests if r.method == 'POST' and '/wp/v2/media?' in r.url)
    assert upload.headers['Content-Type'] == 'image/png'


@pytest.mark.parametrize('omit', [True, False])
def test_repeated_featured_image_checkbox(
    send_app: Flask, admin: FlaskClient, ids: tuple[int, int], omit: bool
) -> None:
    post_id, destination_id = ids
    page_url = f'/admin/post/{post_id}/send'
    assert 'omit_repeated_image' not in admin.get(page_url).get_data(as_text=True)  # sin imagen no se ofrece
    with send_app.app_context():
        post = db.session.get(Post, post_id)
        assert post is not None
        post.content = '![Icono](/static/images/apple-touch-icon.png)\n\nTexto.'
        db.session.commit()
    assert 'name="omit_repeated_image" checked' in admin.get(page_url).get_data(as_text=True)

    http = _wordpress()
    with send_app.app_context():
        post = db.session.get(Post, post_id)
        assert post is not None
        image = load_featured_image(post)
        assert image is not None
    http.add_json('GET', f'{BASE}/wp-json/wp/v2/media?slug={image.slug}', [{'id': 77, 'slug': image.slug}])
    set_http_client(send_app, http)
    _send(admin, post_id, destination_id, **({'omit_repeated_image': 'on'} if omit else {}))

    create = next(r for r in http.requests if r.method == 'POST' and r.url == POSTS)
    assert create.body is not None
    body = json.loads(create.body)
    assert body['featured_media'] == 77
    assert ('<img' in body['content']) is not omit
    assert '<p>Texto.</p>' in body['content']
    # La elección se recuerda para la próxima vez
    checked = 'name="omit_repeated_image" checked' in admin.get(page_url).get_data(as_text=True)
    assert checked is omit


def test_choice_is_kept_when_the_checkbox_is_not_offered(
    send_app: Flask, admin: FlaskClient, ids: tuple[int, int]
) -> None:
    post_id, destination_id = ids
    set_http_client(send_app, _wordpress())
    _send(admin, post_id, destination_id)  # entrada sin imagen: el formulario no trae la casilla
    with send_app.app_context():
        destination = db.session.get(Destination, destination_id)
        assert destination is not None and destination.omit_repeated_image is True


# ── Envíos desactualizados ───────────────────────────────────────────────────

def _edit(admin: FlaskClient, post_id: int, content: str) -> None:
    response = admin.post(f'/admin/post/{post_id}/edit', data={
        'title': 'Para enviar', 'content': content, 'summary': 'Resumen', 'tags': 'flask', 'action': 'publish',
    })
    assert response.status_code == 302


ORIGINAL = 'Texto con [enlace](/blog).'


def test_outdated_notice_appears_and_disappears(send_app: Flask, admin: FlaskClient, ids: tuple[int, int]) -> None:
    post_id, destination_id = ids
    set_http_client(send_app, _wordpress())
    pages = ('/admin/', f'/admin/post/{post_id}/edit')
    send_page = f'/admin/post/{post_id}/send'
    notice = 'Hay cambios sin enviar a WP.'

    _edit(admin, post_id, 'Aún sin enviar')
    assert all(notice not in admin.get(url).get_data(as_text=True) for url in pages)

    _edit(admin, post_id, ORIGINAL)
    _send(admin, post_id, destination_id)
    _edit(admin, post_id, ORIGINAL)  # guardar sin cambios no avisa
    admin.get('/post/para-enviar')  # ni una visita
    admin.post(f'/admin/post/{post_id}/toggle')  # ni despublicar
    assert all(notice not in admin.get(url).get_data(as_text=True) for url in pages)
    assert 'Al día' in admin.get(send_page).get_data(as_text=True)

    _edit(admin, post_id, 'Texto nuevo')
    assert all(notice in admin.get(url).get_data(as_text=True) for url in pages)
    assert 'Hay cambios sin enviar</span>' in admin.get(send_page).get_data(as_text=True)

    _send(admin, post_id, destination_id)
    assert all(notice not in admin.get(url).get_data(as_text=True) for url in pages)


def test_failed_resend_keeps_the_notice(send_app: Flask, admin: FlaskClient, ids: tuple[int, int]) -> None:
    post_id, destination_id = ids
    http = _wordpress()
    set_http_client(send_app, http)
    _send(admin, post_id, destination_id)
    _edit(admin, post_id, 'Texto nuevo')
    http.add('POST', f'{POSTS}/42', HttpRequestError('network', 'No se ha podido conectar.'))
    _send(admin, post_id, destination_id)
    assert 'Hay cambios sin enviar a WP.' in admin.get('/admin/').get_data(as_text=True)


def test_inactive_destination_has_no_notice(send_app: Flask, admin: FlaskClient, ids: tuple[int, int]) -> None:
    post_id, destination_id = ids
    set_http_client(send_app, _wordpress())
    _send(admin, post_id, destination_id)
    _edit(admin, post_id, 'Texto nuevo')
    with send_app.app_context():
        destination = db.session.get(Destination, destination_id)
        assert destination is not None
        destination.is_active = False
        db.session.commit()
    assert 'cambios sin enviar' not in admin.get('/admin/').get_data(as_text=True)


@pytest.mark.parametrize(('minutes', 'expected'), [(5, True), (-5, False)])
def test_sends_without_hash_compare_dates(
    send_app: Flask, admin: FlaskClient, ids: tuple[int, int], minutes: int, expected: bool
) -> None:
    post_id, destination_id = ids
    set_http_client(send_app, _wordpress())
    _send(admin, post_id, destination_id)
    with send_app.app_context():
        send = db.session.query(PostSend).one()
        post = db.session.get(Post, post_id)
        assert post is not None
        send.content_hash = None
        post.updated_at = send.created_at + timedelta(minutes=minutes)
        db.session.commit()
    html = admin.get('/admin/').get_data(as_text=True)
    assert ('Puede que haya cambios sin enviar a WP.' in html) is expected


def test_outdated_message_joins_names() -> None:
    now = datetime(2026, 12, 28)
    states = [SendState(1, 'A', now, 'yes'), SendState(2, 'B', now, 'yes'), SendState(3, 'C', now, 'yes'),
              SendState(4, 'D', now, 'maybe'), SendState(5, 'E', now, 'none')]
    assert outdated_message(states) == (
        'Hay cambios sin enviar a A, B y C. Puede que haya cambios sin enviar a D.'
    )
    assert outdated_message(states[4:]) is None
