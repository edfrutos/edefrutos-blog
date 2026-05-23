"""Integración opt-in contra PostgreSQL (INFRA-02)."""

from __future__ import annotations

import json
import os

import pytest
from sqlalchemy import inspect

from models import db
from tests.conftest import ADMIN_PASSWORD, ADMIN_USERNAME
from tests.helpers.pg_app import create_pg_app

pytestmark = pytest.mark.postgresql


@pytest.fixture(scope='module')
def pg_app():
    """App Flask conectada a PostgreSQL vía TEST_DATABASE_URL."""
    url = os.environ.get('TEST_DATABASE_URL')
    if not url:
        pytest.skip('TEST_DATABASE_URL not set')
    app = create_pg_app(url)
    app.config.update({
        'MAIL_USERNAME': 'smtp-user@localhost',
        'MAIL_PASSWORD': 'fake-pass-for-ci',
        'MAIL_DEFAULT_SENDER': 'smtp-user@localhost',
        'ADMIN_EMAIL': 'contact-admin@localhost',
    })
    yield app


@pytest.fixture(scope='module')
def pg_client(pg_app):
    return pg_app.test_client()


def test_pg_upgrade_creates_schema(pg_app):
    """Alembic upgrade crea tablas users y posts en PostgreSQL."""
    with pg_app.app_context():
        tables = set(inspect(db.engine).get_table_names())
    assert 'users' in tables
    assert 'posts' in tables


def test_pg_health_ok(pg_client):
    """GET /health responde 200 con base de datos accesible."""
    response = pg_client.get('/health')
    assert response.status_code == 200

    payload = json.loads(response.data)
    assert payload['status'] in ('healthy', 'degraded')
    assert payload['database'] == 'healthy'


def test_pg_admin_login(pg_client):
    """Login admin seed redirige al blog."""
    response = pg_client.post(
        '/auth/login',
        data={'username': ADMIN_USERNAME, 'password': ADMIN_PASSWORD},
    )
    assert response.status_code == 302
    assert '/blog' in response.location or response.location.endswith('/')
