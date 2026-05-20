"""Tests de integración: login y protección CSRF (TEST-07)."""

from __future__ import annotations

from tests.conftest import ADMIN_PASSWORD, ADMIN_USERNAME
from tests.integration.conftest import extract_csrf_token


def test_login_post_without_csrf_returns_400(csrf_client):
    response = csrf_client.post(
        '/auth/login',
        data={'username': ADMIN_USERNAME, 'password': ADMIN_PASSWORD},
    )
    assert response.status_code == 400, (
        f'POST sin csrf_token debe devolver 400, obtuvo {response.status_code}'
    )


def test_login_valid_credentials_with_csrf_redirects(csrf_client):
    login_page = csrf_client.get('/auth/login')
    token = extract_csrf_token(login_page.data.decode())

    response = csrf_client.post(
        '/auth/login',
        data={
            'username': ADMIN_USERNAME,
            'password': ADMIN_PASSWORD,
            'csrf_token': token,
        },
    )
    assert response.status_code == 302, f'Login esperado 302, obtuvo {response.status_code}'
    assert '/blog' in (response.location or ''), f'Redirect inesperado: {response.location}'


def test_login_invalid_credentials_with_csrf_returns_200(csrf_client):
    login_page = csrf_client.get('/auth/login')
    token = extract_csrf_token(login_page.data.decode())

    response = csrf_client.post(
        '/auth/login',
        data={
            'username': ADMIN_USERNAME,
            'password': 'wrong-password',
            'csrf_token': token,
        },
    )
    assert response.status_code == 200, (
        f'Credenciales inválidas deben devolver 200, obtuvo {response.status_code}'
    )


def test_api_status_without_csrf_token_still_works(csrf_client):
    response = csrf_client.get('/api/status')
    assert response.status_code == 200, (
        f'API exempt debe responder 200, obtuvo {response.status_code}'
    )


def test_protected_post_with_csrf_after_login(csrf_client):
    login_page = csrf_client.get('/auth/login')
    login_token = extract_csrf_token(login_page.data.decode())
    csrf_client.post(
        '/auth/login',
        data={
            'username': ADMIN_USERNAME,
            'password': ADMIN_PASSWORD,
            'csrf_token': login_token,
        },
    )

    new_post_page = csrf_client.get('/admin/post/new')
    assert new_post_page.status_code == 200
    post_token = extract_csrf_token(new_post_page.data.decode())

    response = csrf_client.post(
        '/admin/post/new',
        data={
            'title': 'Entrada con CSRF',
            'content': '## Contenido\n\nValidación CSRF en admin.',
            'summary': 'Resumen',
            'tags': 'csrf',
            'action': 'publish',
            'csrf_token': post_token,
        },
        follow_redirects=True,
    )
    assert response.status_code == 200, (
        f'POST admin con CSRF debe completar, obtuvo {response.status_code}'
    )
