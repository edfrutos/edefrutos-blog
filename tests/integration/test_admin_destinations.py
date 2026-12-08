"""Integración: destinos en el admin (DEST-01..04) con cliente HTTP simulado."""

from __future__ import annotations

import logging
from collections.abc import Generator
from typing import Any

import pytest
from cryptography.fernet import Fernet
from flask import Flask
from flask.testing import FlaskClient

from app import create_app
from models import db
from models.destination import Destination
from models.user import User
from tests.conftest import ADMIN_PASSWORD, ADMIN_USERNAME
from tests.integration.conftest import extract_csrf_token
from utils.destinations.app import init_destinations, set_http_client
from utils.destinations.fake import FakeHttpClient, wordpress_site

SECRET = 'Zq9x Kp2m Lw7n Rt4v Yb8c Hd3f'
BASE = 'https://blog.example.com'
FORM = {
    'name': 'Blog empresa', 'base_url': 'https://blog.example.com/', 'username': 'editora',
    'app_password': SECRET, 'default_status': 'draft', 'is_active': 'on', 'ai_provider': '', 'ai_model': '',
}


def _make_app(*, key: str | None = None, csrf: bool = False) -> Flask:
    application = create_app('testing')
    application.config.update(
        WTF_CSRF_ENABLED=csrf,
        DESTINATION_SECRET_KEY=key if key is not None else Fernet.generate_key().decode(),
    )
    init_destinations(application)
    return application


def _login(client: FlaskClient, username: str = ADMIN_USERNAME, password: str = ADMIN_PASSWORD) -> None:
    assert client.post('/auth/login', data={'username': username, 'password': password}).status_code == 302


@pytest.fixture()
def dest_app() -> Generator[Flask, None, None]:
    yield _make_app()


@pytest.fixture()
def admin(dest_app: Flask) -> FlaskClient:
    client = dest_app.test_client()
    _login(client)
    return client


def _create(admin: FlaskClient, **overrides: str) -> None:
    response = admin.post('/admin/destinations/new', data={**FORM, **overrides})
    assert response.status_code == 302, response.get_data(as_text=True)


def _only(dest_app: Flask) -> Destination:
    with dest_app.app_context():
        destination = db.session.query(Destination).one()
        db.session.expunge(destination)
        return destination


# ── Alta, listado y edición ──────────────────────────────────────────────────

def test_create_encrypts_credential_and_never_shows_it(dest_app: Flask, admin: FlaskClient) -> None:
    _create(admin)
    destination = _only(dest_app)
    assert destination.base_url == BASE
    assert destination.default_status == 'draft' and destination.is_active
    assert SECRET not in destination.credential_encrypted
    assert SECRET not in repr(destination) and destination.credential_encrypted not in repr(destination)

    for url in ('/admin/destinations', f'/admin/destinations/{destination.id}/edit'):
        html = admin.get(url).get_data(as_text=True)
        assert SECRET not in html
        assert destination.credential_encrypted not in html
    assert 'Blog empresa' in admin.get('/admin/destinations').get_data(as_text=True)


def test_rerender_after_error_does_not_echo_credential(admin: FlaskClient) -> None:
    response = admin.post('/admin/destinations/new', data={**FORM, 'base_url': 'http://blog.example.com'})
    assert response.status_code == 400
    html = response.get_data(as_text=True)
    assert 'Solo se admiten URLs https://' in html
    assert SECRET not in html
    assert 'value="Blog empresa"' in html  # el resto de campos se conserva


def test_edit_blank_password_keeps_saved_one(dest_app: Flask, admin: FlaskClient) -> None:
    _create(admin)
    before = _only(dest_app)
    response = admin.post(f'/admin/destinations/{before.id}/edit',
                          data={**FORM, 'app_password': '', 'name': 'Renombrado', 'is_active': ''})
    assert response.status_code == 302
    after = _only(dest_app)
    assert after.credential_encrypted == before.credential_encrypted
    assert after.name == 'Renombrado' and not after.is_active


def test_edit_new_password_replaces_and_resets_check(dest_app: Flask, admin: FlaskClient) -> None:
    _create(admin)
    destination = _only(dest_app)
    set_http_client(dest_app, wordpress_site(BASE))
    admin.post(f'/admin/destinations/{destination.id}/test')
    assert _only(dest_app).last_check_code == 'ok'

    admin.post(f'/admin/destinations/{destination.id}/edit', data={**FORM, 'app_password': 'otra clave'})
    after = _only(dest_app)
    assert after.credential_encrypted != destination.credential_encrypted
    assert after.last_check_code is None


def test_duplicate_name_rejected(admin: FlaskClient) -> None:
    _create(admin)
    response = admin.post('/admin/destinations/new', data=FORM)
    assert response.status_code == 400
    assert 'Ya existe un destino con ese nombre.' in response.get_data(as_text=True)


@pytest.mark.parametrize('url', [
    'http://blog.example.com', 'https://localhost', 'https://127.0.0.1', 'https://192.168.1.5',
    'https://169.254.169.254', 'https://[::1]', 'https://blog.example.com:8080', 'gopher://x.example.com',
])
def test_ssrf_urls_rejected(dest_app: Flask, admin: FlaskClient, url: str) -> None:
    response = admin.post('/admin/destinations/new', data={**FORM, 'base_url': url})
    assert response.status_code == 400
    with dest_app.app_context():
        assert db.session.query(Destination).count() == 0


def test_delete(dest_app: Flask, admin: FlaskClient) -> None:
    _create(admin)
    destination = _only(dest_app)
    assert admin.post(f'/admin/destinations/{destination.id}/delete').status_code == 302
    with dest_app.app_context():
        assert db.session.query(Destination).count() == 0


# ── Probar conexión ──────────────────────────────────────────────────────────

def test_connection_ok_records_result(dest_app: Flask, admin: FlaskClient) -> None:
    _create(admin)
    destination = _only(dest_app)
    http = wordpress_site(BASE)
    set_http_client(dest_app, http)

    response = admin.post(f'/admin/destinations/{destination.id}/test', follow_redirects=True)

    html = response.get_data(as_text=True)
    assert 'Conexión correcta como Editora.' in html
    assert SECRET not in html
    checked = _only(dest_app)
    assert checked.last_check_code == 'ok' and checked.last_check_at is not None
    assert all(r.method == 'GET' for r in http.requests)  # no crea contenido


@pytest.mark.parametrize(('setup', 'code', 'text'), [
    (lambda h: h.add_json('GET', f'{BASE}/wp-json/wp/v2/users/me?context=edit', {'code': 'x'}, 401),
     'invalid_credentials', 'contraseña de aplicación incorrectos'),
    (lambda h: h.add_json('GET', f'{BASE}/wp-json/', {'x': 1}, 404), 'rest_disabled', 'REST API'),
])
def test_connection_failures_are_distinguished(dest_app: Flask, admin: FlaskClient, setup: Any, code: str, text: str) -> None:
    _create(admin)
    destination = _only(dest_app)
    http = wordpress_site(BASE)
    setup(http)
    set_http_client(dest_app, http)
    html = admin.post(f'/admin/destinations/{destination.id}/test', follow_redirects=True).get_data(as_text=True)
    assert text in html
    assert _only(dest_app).last_check_code == code


def test_connection_unreachable(dest_app: Flask, admin: FlaskClient) -> None:
    from utils.destinations.http import HttpRequestError

    _create(admin)
    destination = _only(dest_app)
    http = FakeHttpClient()
    http.add('GET', f'{BASE}/wp-json/', HttpRequestError('timeout', 'El sitio no ha respondido a tiempo.'))
    set_http_client(dest_app, http)
    html = admin.post(f'/admin/destinations/{destination.id}/test', follow_redirects=True).get_data(as_text=True)
    assert 'El sitio no ha respondido a tiempo.' in html
    assert _only(dest_app).last_check_code == 'unreachable'


def test_connection_with_rotated_key_asks_for_password_again(dest_app: Flask, admin: FlaskClient) -> None:
    _create(admin)
    destination = _only(dest_app)
    dest_app.config['DESTINATION_SECRET_KEY'] = Fernet.generate_key().decode()
    init_destinations(dest_app)
    response = admin.post(f'/admin/destinations/{destination.id}/test')
    assert response.status_code == 302
    assert response.headers['Location'].endswith(f'/admin/destinations/{destination.id}/edit')
    assert _only(dest_app).last_check_code == 'credential_unreadable'


# ── La credencial no aparece en logs ni en JSON ──────────────────────────────

def test_credential_not_in_logs(dest_app: Flask, admin: FlaskClient, caplog: pytest.LogCaptureFixture,
                                capsys: pytest.CaptureFixture[str]) -> None:
    caplog.set_level(logging.DEBUG)
    _create(admin)
    destination = _only(dest_app)
    set_http_client(dest_app, wordpress_site(BASE))
    admin.post(f'/admin/destinations/{destination.id}/test')
    admin.post(f'/admin/destinations/{destination.id}/edit', data={**FORM, 'app_password': SECRET + 'x'})

    captured = capsys.readouterr()
    output = caplog.text + captured.out + captured.err
    assert 'destination_saved' in output and 'destination_checked' in output
    assert SECRET not in output
    assert destination.credential_encrypted not in output


def test_credential_not_in_json_endpoints(dest_app: Flask, admin: FlaskClient) -> None:
    _create(admin)
    for url in ('/health', '/api/posts'):
        response = admin.get(url)
        assert SECRET not in response.get_data(as_text=True)
    health = admin.get('/health').get_json()
    assert health['destinations'] == {'configured': True, 'reason': None}


# ── Sin clave, permisos y CSRF ───────────────────────────────────────────────

def test_without_key_destinations_are_disabled() -> None:
    application = _make_app(key='')
    client = application.test_client()
    _login(client)
    html = client.get('/admin/destinations').get_data(as_text=True)
    assert 'falta DESTINATION_SECRET_KEY' in html
    response = client.post('/admin/destinations/new', data=FORM)
    assert response.status_code == 503
    with application.app_context():
        assert db.session.query(Destination).count() == 0
    assert client.get('/health').get_json()['destinations'] == {'configured': False, 'reason': 'missing_key'}


def test_non_admin_and_anonymous_rejected(dest_app: Flask) -> None:
    assert dest_app.test_client().get('/admin/destinations').status_code == 302
    with dest_app.app_context():
        user = User.create_user('autora', 'autora@example.com', 'Segura123!')
        user.is_approved = True
        user.is_active = True
        db.session.add(user)
        db.session.commit()
    client = dest_app.test_client()
    _login(client, 'autora', 'Segura123!')
    assert client.get('/admin/destinations').status_code == 403
    assert client.post('/admin/destinations/new', data=FORM).status_code == 403


def test_csrf_required() -> None:
    application = _make_app(csrf=True)
    client = application.test_client()
    token = extract_csrf_token(client.get('/auth/login').get_data(as_text=True))
    client.post('/auth/login', data={'username': ADMIN_USERNAME, 'password': ADMIN_PASSWORD, 'csrf_token': token})
    assert client.post('/admin/destinations/new', data=FORM).status_code == 400
    token = extract_csrf_token(client.get('/admin/destinations/new').get_data(as_text=True))
    assert client.post('/admin/destinations/new', data={**FORM, 'csrf_token': token}).status_code == 302


def test_nav_and_form_markup(admin: FlaskClient) -> None:
    html = admin.get('/admin/destinations/new').get_data(as_text=True)
    assert 'href="/admin/destinations"' in html
    assert 'class="active" aria-current="page">Destinos' in html
    assert 'type="password" id="app_password" name="app_password" value=""' in html
    assert 'autocomplete="new-password"' in html
    form_html = html.split('<form method="POST" class="post-form destination-form"')[1].split('</form>')[0]
    assert 'style=' not in form_html
