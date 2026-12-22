"""Salir siempre visible con sesión; recuperar contraseña y crear cuenta a la vista en el acceso."""

from __future__ import annotations


def test_login_page_offers_password_recovery_and_new_account(app):
    html = app.test_client().get('/auth/login').data.decode()
    assert '<a href="/auth/forgot-password" class="btn btn-outline">¿Olvidaste tu contraseña?</a>' in html
    assert '<a href="/auth/register" class="btn btn-outline">Crear cuenta nueva</a>' in html


def test_anonymous_nav_has_register_and_login_but_no_logout(app):
    html = app.test_client().get('/blog').data.decode()
    assert 'href="/auth/register"' in html and 'href="/auth/login"' in html
    assert 'href="/auth/logout"' not in html


def test_logged_in_nav_shows_logout_button_outside_the_menu(logged_in_client):
    html = logged_in_client.get('/blog').data.decode()
    assert '<a href="/auth/logout" class="btn-nav">Salir</a>' in html
    assert 'href="/auth/register"' not in html
