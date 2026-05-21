"""Tests de integración: redirect post-login seguro (SEC-01b)."""

from __future__ import annotations

from tests.conftest import ADMIN_PASSWORD, ADMIN_USERNAME
from tests.integration.conftest import extract_csrf_token


def test_login_external_next_redirects_to_blog(csrf_client):
    login_page = csrf_client.get('/auth/login?next=https://attacker.example/steal')
    assert login_page.status_code == 200
    token = extract_csrf_token(login_page.data.decode())

    response = csrf_client.post(
        '/auth/login',
        data={
            'username': ADMIN_USERNAME,
            'password': ADMIN_PASSWORD,
            'csrf_token': token,
        },
    )
    assert response.status_code == 302
    location = response.location or ''
    assert 'attacker.example' not in location
    assert '/blog' in location


def test_login_internal_next_redirects_to_target(csrf_client):
    login_page = csrf_client.get('/auth/login?next=/admin')
    assert login_page.status_code == 200
    html = login_page.data.decode()
    assert 'name="next"' in html
    assert 'value="/admin"' in html
    token = extract_csrf_token(html)

    response = csrf_client.post(
        '/auth/login',
        data={
            'username': ADMIN_USERNAME,
            'password': ADMIN_PASSWORD,
            'csrf_token': token,
            'next': '/admin',
        },
    )
    assert response.status_code == 302
    assert '/admin' in (response.location or '')
