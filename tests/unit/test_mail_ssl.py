"""SMTPS (puerto 465): MAIL_USE_SSL desde el entorno y sonda SMTP coherente."""

from __future__ import annotations

import importlib
from unittest.mock import MagicMock, patch

import pytest

from app import create_app


@pytest.mark.parametrize('value, expected', [
    ('true', True), ('1', True), ('on', True), ('false', False), (None, False),
])
def test_mail_use_ssl_from_env(monkeypatch, value, expected):
    if value is None:
        monkeypatch.delenv('MAIL_USE_SSL', raising=False)
    else:
        monkeypatch.setenv('MAIL_USE_SSL', value)
    import config.config as cfg
    cfg = importlib.reload(cfg)
    try:
        assert cfg.Config.MAIL_USE_SSL is expected
    finally:
        monkeypatch.delenv('MAIL_USE_SSL', raising=False)
        importlib.reload(cfg)


def _probe(app):
    from utils.mail import mail_config_status
    with app.app_context():
        return mail_config_status(smtp_probe=True)


@pytest.fixture
def smtp_app():
    app = create_app('testing')
    app.config.update({
        'MAIL_SERVER': 'mail.example.com',
        'MAIL_USERNAME': 'admin@example.com',
        'MAIL_PASSWORD': 'x',
        'MAIL_DEFAULT_SENDER': 'admin@example.com',
    })
    return app


def test_probe_uses_smtp_ssl_when_use_ssl(smtp_app):
    smtp_app.config.update({'MAIL_PORT': 465, 'MAIL_USE_SSL': True,
                            'MAIL_USE_TLS': False})
    with patch('utils.mail.smtplib.SMTP_SSL') as ssl_cls, \
            patch('utils.mail.smtplib.SMTP') as plain_cls:
        result = _probe(smtp_app)
    assert result['smtp'] == 'ok'
    assert result['use_ssl'] is True
    ssl_cls.assert_called_once()
    assert ssl_cls.call_args.args[:2] == ('mail.example.com', 465)
    plain_cls.assert_not_called()


def test_probe_uses_starttls_by_default(smtp_app):
    smtp_app.config.update({'MAIL_PORT': 587, 'MAIL_USE_SSL': False,
                            'MAIL_USE_TLS': True})
    smtp = MagicMock()
    with patch('utils.mail.smtplib.SMTP') as plain_cls, \
            patch('utils.mail.smtplib.SMTP_SSL') as ssl_cls:
        plain_cls.return_value.__enter__.return_value = smtp
        result = _probe(smtp_app)
    assert result['smtp'] == 'ok'
    smtp.starttls.assert_called_once()
    ssl_cls.assert_not_called()
