"""Mensajes flash de aprobar/rechazar usuario según se pueda encolar o no el email de aviso."""

from __future__ import annotations

import pytest

from models import db
from models.user import User


def _pending_user(app, username: str) -> int:
    with app.app_context():
        user = User.create_user(
            username=username,
            email=f'{username}@example.com',
            password='Password123!',
            is_approved=False,
            is_active=False,
        )
        db.session.add(user)
        db.session.commit()
        return user.id


@pytest.fixture
def mail_ok(monkeypatch) -> list[str]:
    """Correo configurado; registra los usuarios a los que se 'envía'."""
    sent: list[str] = []
    monkeypatch.setattr('utils.mail.mail_config_status', lambda: {'configured': True})
    monkeypatch.setattr('utils.mail.send_approved_email', lambda u: sent.append(u.username))
    monkeypatch.setattr('utils.mail.send_rejected_email', lambda u: sent.append(u.username))
    return sent


def test_approve_with_mail_queued_says_email_is_being_sent(app, logged_in_client, mail_ok):
    user_id = _pending_user(app, 'notif-approve-ok')

    html = logged_in_client.post(
        f'/admin/users/{user_id}/approve', follow_redirects=True
    ).data.decode()

    assert 'aprobado. Se le está enviando un email de aviso.' in html
    assert 'no se ha podido enviar' not in html
    assert mail_ok == ['notif-approve-ok']


def test_approve_without_mail_config_warns_instead_of_claiming_notification(
    app, logged_in_client, monkeypatch
):
    user_id = _pending_user(app, 'notif-approve-nocfg')
    monkeypatch.setattr('utils.mail.mail_config_status', lambda: {'configured': False})

    html = logged_in_client.post(
        f'/admin/users/{user_id}/approve', follow_redirects=True
    ).data.decode()

    assert 'aprobado, pero no se ha podido enviar el email de aviso' in html
    assert 'Se le está enviando' not in html
    with app.app_context():
        assert db.session.get(User, user_id).is_approved is True


def test_approve_when_send_raises_warns(app, logged_in_client, mail_ok, monkeypatch):
    user_id = _pending_user(app, 'notif-approve-raise')

    def _boom(_user: User) -> None:
        raise RuntimeError('plantilla rota')

    monkeypatch.setattr('utils.mail.send_approved_email', _boom)

    html = logged_in_client.post(
        f'/admin/users/{user_id}/approve', follow_redirects=True
    ).data.decode()

    assert 'aprobado, pero no se ha podido enviar el email de aviso' in html


def test_reject_with_mail_queued_has_no_warning(app, logged_in_client, mail_ok):
    user_id = _pending_user(app, 'notif-reject-ok')

    html = logged_in_client.post(
        f'/admin/users/{user_id}/reject', follow_redirects=True
    ).data.decode()

    assert 'rechazado/desactivado.' in html
    assert 'No se ha podido enviar el email de aviso' not in html
    assert mail_ok == ['notif-reject-ok']


def test_reject_without_mail_config_warns(app, logged_in_client, monkeypatch):
    user_id = _pending_user(app, 'notif-reject-nocfg')
    monkeypatch.setattr('utils.mail.mail_config_status', lambda: {'configured': False})

    html = logged_in_client.post(
        f'/admin/users/{user_id}/reject', follow_redirects=True
    ).data.decode()

    assert 'rechazado/desactivado.' in html
    assert 'No se ha podido enviar el email de aviso al usuario.' in html
