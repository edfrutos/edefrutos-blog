"""Detrás del proxy inverso: IP real del visitante y enlaces de los correos."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from flask import Flask, jsonify, request

from app import create_app
from config.config import ProductionConfig, TestingConfig
from models import db
from models.user import User
from utils.mail import send_approval_pending_email, send_approved_email, send_reset_email
from utils.rate_limit import clear_rate_limits

PROXY = '172.18.0.1'


def _app(monkeypatch: pytest.MonkeyPatch, hops: int) -> Flask:
    monkeypatch.setattr(TestingConfig, 'TRUSTED_PROXY_HOPS', hops)
    application = create_app('testing')

    @application.route('/_quien')
    def _quien():  # pyright: ignore[reportUnusedFunction]
        return jsonify(ip=request.remote_addr, scheme=request.scheme, host=request.host)

    return application


def _get(application: Flask, **headers: str):
    return application.test_client().get(
        '/_quien', headers={k.replace('_', '-'): v for k, v in headers.items()},
        environ_base={'REMOTE_ADDR': PROXY},
    ).get_json()


def test_production_trusts_one_proxy_by_default() -> None:
    assert ProductionConfig.TRUSTED_PROXY_HOPS == 1


def test_proxy_headers_give_real_ip_and_scheme(monkeypatch: pytest.MonkeyPatch) -> None:
    data = _get(_app(monkeypatch, 1), X_Forwarded_For='203.0.113.7', X_Forwarded_Proto='https',
                X_Forwarded_Host='malo.example')
    assert data == {'ip': '203.0.113.7', 'scheme': 'https', 'host': 'localhost'}


def test_client_cannot_spoof_ip_behind_proxy(monkeypatch: pytest.MonkeyPatch) -> None:
    # Nginx añade la IP real al final de lo que mande el cliente
    data = _get(_app(monkeypatch, 1), X_Forwarded_For='1.1.1.1, 203.0.113.7')
    assert data['ip'] == '203.0.113.7'


def test_without_proxy_headers_are_ignored(monkeypatch: pytest.MonkeyPatch) -> None:
    data = _get(_app(monkeypatch, 0), X_Forwarded_For='203.0.113.7', X_Forwarded_Proto='https')
    assert data['ip'] == PROXY and data['scheme'] == 'http'


def test_contact_limit_is_per_visitor_behind_proxy(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _app(monkeypatch, 1).test_client()
    clear_rate_limits()

    def post(ip: str) -> int:
        return client.post('/contacto', data={}, headers={'X-Forwarded-For': ip},
                           environ_base={'REMOTE_ADDR': PROXY}).status_code

    try:
        assert [post('203.0.113.7') == 429 for _ in range(4)] == [False, False, False, True]
        assert post('203.0.113.8') != 429
    finally:
        clear_rate_limits()


def test_email_links_use_site_url_not_request_host(app: Flask) -> None:
    with app.test_request_context('/', base_url='http://malo.example'):
        user = User.create_user(username='lectora', email='lectora@example.com', password='Clave-1234')
        db.session.add(user)
        db.session.commit()
        with patch('utils.mail._enqueue_simple_email') as enqueue:
            send_reset_email(user)
            send_approved_email(user)
            send_approval_pending_email(user)
        assert enqueue.call_count >= 2
        for call in enqueue.call_args_list:
            body = call.kwargs['html'] + call.kwargs['text']
            assert 'https://test.example.com/' in body and 'malo.example' not in body
