"""Cabeceras de seguridad, CORS y datos que no debe enseñar la API pública."""

from __future__ import annotations

import pytest
from flask.testing import FlaskClient


@pytest.mark.parametrize('path', ['/blog', '/auth/login', '/api/posts', '/no-existe'])
def test_security_headers_on_every_response(client: FlaskClient, path: str) -> None:
    headers = client.get(path).headers
    assert headers['X-Frame-Options'] == 'SAMEORIGIN'
    assert headers['X-Content-Type-Options'] == 'nosniff'
    assert headers['Referrer-Policy'] == 'strict-origin-when-cross-origin'
    assert "frame-ancestors 'self'" in headers['Content-Security-Policy']


def test_hsts_only_over_https(client: FlaskClient) -> None:
    assert 'Strict-Transport-Security' not in client.get('/blog').headers
    secure = client.get('/blog', base_url='https://localhost')
    assert secure.headers['Strict-Transport-Security'].startswith('max-age=')


def test_cors_only_in_api(client: FlaskClient) -> None:
    origin = {'Origin': 'https://otra.example.com'}
    api = client.get('/api/posts', headers=origin).headers
    assert api['Access-Control-Allow-Origin'] in ('*', origin['Origin'])
    assert 'Access-Control-Allow-Credentials' not in api
    for path in ('/blog', '/auth/login', '/health'):
        assert 'Access-Control-Allow-Origin' not in client.get(path, headers=origin).headers


def test_api_status_does_not_count_users(client: FlaskClient) -> None:
    assert 'users_total' not in client.get('/api/status').get_json()
