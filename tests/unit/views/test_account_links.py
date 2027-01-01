"""Salir siempre visible con sesión; recuperar contraseña a la vista; crear cuenta, solo con el registro abierto."""

from __future__ import annotations

import pytest

from models.user import User

NEW_ACCOUNT = {
    'username': 'visitante',
    'email': 'visitante@example.com',
    'password': 'una-clave-larga',
    'password2': 'una-clave-larga',
}


@pytest.fixture
def open_registration(app):
    app.config['REGISTRATION_ENABLED'] = True


def test_login_page_offers_password_recovery_and_new_account(app, open_registration):
    html = app.test_client().get('/auth/login').data.decode()
    assert '<a href="/auth/forgot-password" class="btn btn-outline">¿Olvidaste tu contraseña?</a>' in html
    assert '<a href="/auth/register" class="btn btn-outline">Crear cuenta nueva</a>' in html


def test_anonymous_nav_has_register_and_login_but_no_logout(app, open_registration):
    html = app.test_client().get('/blog').data.decode()
    assert 'href="/auth/register"' in html and 'href="/auth/login"' in html
    assert 'href="/auth/logout"' not in html


def test_logged_in_nav_shows_logout_button_outside_the_menu(logged_in_client):
    html = logged_in_client.get('/blog').data.decode()
    assert '<a href="/auth/logout" class="btn-nav">Salir</a>' in html
    assert 'href="/auth/register"' not in html


@pytest.mark.parametrize('path', ['/blog', '/auth/login'])
def test_closed_registration_hides_every_link_but_keeps_login(app, path):
    html = app.test_client().get(path).data.decode()
    assert '/auth/register' not in html
    assert 'href="/auth/login"' in html


@pytest.mark.parametrize('method', ['get', 'post'])
def test_closed_registration_sends_to_login_and_creates_nothing(app, method):
    client = app.test_client()
    data = NEW_ACCOUNT if method == 'post' else None
    response = getattr(client, method)('/auth/register', data=data)
    assert response.status_code == 302 and response.location == '/auth/login'
    assert 'El registro está cerrado' in client.get('/auth/login').data.decode()
    assert User.query.filter_by(username='visitante').first() is None


def test_open_registration_leaves_the_account_pending(app, open_registration):
    response = app.test_client().post('/auth/register', data=NEW_ACCOUNT)
    assert response.location == '/auth/pending'
    assert User.query.filter_by(username='visitante').one().is_approved is False
