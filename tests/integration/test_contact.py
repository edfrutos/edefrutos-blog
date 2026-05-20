"""Tests de integración: formulario de contacto con email mockeado (TEST-08)."""

from __future__ import annotations

import pytest

from tests.integration.conftest import extract_csrf_token


def _contact_payload(csrf_token: str, **overrides) -> dict[str, str]:
    data = {
        'name': 'Usuario Prueba',
        'email': 'visitor@example.com',
        'subject': 'Consulta de integración',
        'message': 'Mensaje de prueba con más de diez caracteres.',
        'website': '',
        'csrf_token': csrf_token,
    }
    data.update(overrides)
    return data


def test_contact_post_with_csrf_enqueues_email(csrf_client, monkeypatch):
    captured: dict = {}

    def fake_enqueue(msg, *, context: str = 'email'):
        captured['context'] = context
        captured['recipients'] = list(getattr(msg, 'recipients', []) or [])

    monkeypatch.setattr('utils.mail.enqueue_message', fake_enqueue)

    page = csrf_client.get('/contacto')
    token = extract_csrf_token(page.data.decode())

    response = csrf_client.post('/contacto', data=_contact_payload(token), follow_redirects=True)
    assert response.status_code == 200
    assert captured.get('context') == 'contact_form'
    assert 'contact-admin@localhost' in captured.get('recipients', [])


def test_contact_honeypot_silent_success_no_enqueue(csrf_client, monkeypatch):
    called = []

    def fake_enqueue(*args, **kwargs):
        called.append(True)

    monkeypatch.setattr('utils.mail.enqueue_message', fake_enqueue)

    page = csrf_client.get('/contacto')
    token = extract_csrf_token(page.data.decode())

    response = csrf_client.post(
        '/contacto',
        data=_contact_payload(token, website='http://spam.bot'),
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert called == [], 'Honeypot no debe encolar email'


def test_contact_missing_admin_email_no_enqueue(monkeypatch):
    from app import create_app

    called = []

    def fake_enqueue(*args, **kwargs):
        called.append(True)

    monkeypatch.setattr('utils.mail.enqueue_message', fake_enqueue)

    app = create_app('testing')
    app.config['WTF_CSRF_ENABLED'] = True
    app.config['ADMIN_EMAIL'] = None

    with app.test_client() as client:
        page = client.get('/contacto')
        token = extract_csrf_token(page.data.decode())
        response = client.post(
            '/contacto',
            data=_contact_payload(token),
            follow_redirects=True,
        )

    assert response.status_code == 200
    assert 'No hemos podido' in response.data.decode()
    assert called == []
