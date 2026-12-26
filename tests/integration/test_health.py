"""Tests de integración: endpoints /health y /health/email (TEST-09)."""

from __future__ import annotations

import json

import pytest

from flask import Flask
from flask.testing import FlaskClient

from app import create_app
from tests.conftest import ADMIN_PASSWORD, ADMIN_USERNAME


def _admin_client(app: Flask) -> FlaskClient:
    client = app.test_client()
    response = client.post('/auth/login', data={'username': ADMIN_USERNAME, 'password': ADMIN_PASSWORD})
    assert response.status_code == 302
    return client


@pytest.fixture
def health_app_valid():
    """App con configuración SMTP y ADMIN_EMAIL explícita (sin depender de .env)."""
    app = create_app('testing')
    app.config.update({
        'MAIL_USERNAME': 'smtp-user@localhost',
        'MAIL_PASSWORD': 'fake-pass-for-ci',
        'MAIL_DEFAULT_SENDER': 'smtp-user@localhost',
        'ADMIN_EMAIL': 'contact-admin@localhost',
    })
    return app


def test_health_valid_config(health_app_valid):
    client = _admin_client(health_app_valid)
    response = client.get('/health')
    assert response.status_code == 200

    payload = json.loads(response.data)
    assert payload['status'] == 'healthy'
    assert 'email' in payload
    assert payload['email']['configured'] is True
    assert payload['email']['admin_email_set'] is True


def test_health_email_configured(health_app_valid):
    client = _admin_client(health_app_valid)
    response = client.get('/health/email')
    assert response.status_code == 200

    payload = json.loads(response.data)
    assert payload['status'] == 'healthy'


def test_health_missing_admin_email(health_app_valid):
    health_app_valid.config['ADMIN_EMAIL'] = None
    client = _admin_client(health_app_valid)
    response = client.get('/health')
    assert response.status_code == 200

    payload = json.loads(response.data)
    assert payload['email']['admin_email_set'] is False


def test_health_email_misconfigured_without_smtp():
    app = create_app('testing')
    app.config.update({
        'MAIL_USERNAME': None,
        'MAIL_PASSWORD': None,
        'MAIL_DEFAULT_SENDER': None,
    })
    client = _admin_client(app)
    response = client.get('/health/email')
    assert response.status_code == 503

    payload = json.loads(response.data)
    assert payload['status'] == 'misconfigured'


def test_health_overall_degraded_without_smtp():
    app = create_app('testing')
    app.config.update({
        'MAIL_USERNAME': None,
        'MAIL_PASSWORD': None,
        'MAIL_DEFAULT_SENDER': None,
    })
    client = _admin_client(app)
    response = client.get('/health')
    assert response.status_code == 200

    payload = json.loads(response.data)
    assert payload['status'] == 'degraded'


# ── Estado de la IA (AI-03) ─────────────────────────────────────────────────

AI_SECRET = 'sk-ant-health-secret-que-no-debe-salir'


def test_health_reports_ai_disabled_in_testing(health_app_valid):
    payload = json.loads(_admin_client(health_app_valid).get('/health').data)
    assert payload['ai'] == {
        'configured': False,
        'provider': 'none',
        'model': 'claude-opus-5-5',
        'reason': 'disabled',
    }
    # La IA es opcional: no degrada el estado global
    assert payload['status'] == 'healthy'


def test_health_never_exposes_ai_key(health_app_valid):
    from utils.ai import init_ai

    health_app_valid.config.update({
        'AI_PROVIDER': 'anthropic',
        'ANTHROPIC_API_KEY': AI_SECRET,
    })
    init_ai(health_app_valid, allow_fake=False)
    response = _admin_client(health_app_valid).get('/health')
    assert AI_SECRET not in response.get_data(as_text=True)
    payload = json.loads(response.data)
    assert payload['ai']['provider'] == 'anthropic'
    assert payload['status'] == 'healthy'


def test_health_ai_configured_with_fake(health_app_valid):
    from utils.ai import init_ai

    health_app_valid.config['AI_PROVIDER'] = 'fake'
    init_ai(health_app_valid, allow_fake=True)
    payload = json.loads(_admin_client(health_app_valid).get('/health').data)
    assert payload['ai']['configured'] is True
    assert 'reason' not in payload['ai']


# ── Sin sesión de administrador ─────────────────────────────────────────────

def test_public_health_is_minimal(health_app_valid):
    payload = health_app_valid.test_client().get('/health').get_json()
    assert set(payload) == {'status', 'database', 'version', 'timestamp'}
    assert payload['status'] == 'healthy'


@pytest.mark.parametrize('path', ['/health/email?probe=1', '/metrics', '/info'])
def test_technical_pages_require_admin(health_app_valid, path):
    response = health_app_valid.test_client().get(path)
    assert response.status_code == 302
    assert '/auth/login' in response.headers['Location']
    assert _admin_client(health_app_valid).get(path.split('?')[0]).status_code == 200


def test_database_error_is_not_exposed(health_app_valid, monkeypatch):
    from models import db

    def _fail(*args, **kwargs):
        raise RuntimeError('host-interno:3306')

    client = health_app_valid.test_client()
    monkeypatch.setattr(db.session, 'execute', _fail)
    response = client.get('/health')
    assert response.status_code == 503
    assert 'host-interno' not in response.get_data(as_text=True)
