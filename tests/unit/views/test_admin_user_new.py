"""Alta de usuarios desde el panel: con contraseña inicial o con invitación por email."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from models import db
from models.user import User


def _form(username: str, **extra: str) -> dict[str, str]:
    return {'username': username, 'email': f'{username}@example.com', 'first_name': 'Ana', **extra}


@pytest.fixture
def invites(monkeypatch) -> list[str]:
    """Correo configurado; registra a quién se 'envía' la invitación."""
    sent: list[str] = []
    monkeypatch.setattr('utils.mail.mail_config_status', lambda: {'configured': True})
    monkeypatch.setattr('utils.mail.send_invite_email', lambda u: sent.append(u.username))
    return sent


def test_users_page_links_to_new_user(logged_in_client):
    html = logged_in_client.get('/admin/users').data.decode()
    assert 'href="/admin/users/new"' in html
    assert logged_in_client.get('/admin/users/new').status_code == 200


def test_create_with_password_can_log_in_and_sends_nothing(app, logged_in_client, invites):
    data = _form('alta-con-clave', password='Clave-segura-1', password2='Clave-segura-1', is_admin='on')
    html = logged_in_client.post('/admin/users/new', data=data, follow_redirects=True).data.decode()

    assert 'Ya puede entrar con la contraseña que le has puesto' in html
    assert invites == []
    with app.app_context():
        user = User.query.filter_by(username='alta-con-clave').one()
        assert user.check_password('Clave-segura-1')
        assert (user.is_approved, user.is_active, user.is_admin) == (True, True, True)
        assert user.first_name == 'Ana'


def test_create_without_password_sends_invite(app, logged_in_client, invites):
    html = logged_in_client.post(
        '/admin/users/new', data=_form('alta-invitada'), follow_redirects=True
    ).data.decode()

    assert 'Le estamos enviando un email para que elija su contraseña' in html
    assert invites == ['alta-invitada']
    with app.app_context():
        user = User.query.filter_by(username='alta-invitada').one()
        assert user.is_admin is False and user.is_approved is True


def test_invite_without_mail_config_is_refused(app, logged_in_client, monkeypatch):
    monkeypatch.setattr('utils.mail.mail_config_status', lambda: {'configured': False})
    html = logged_in_client.post('/admin/users/new', data=_form('alta-sin-correo')).data.decode()

    assert 'El correo no está configurado' in html
    assert 'value="alta-sin-correo"' in html
    with app.app_context():
        assert User.query.filter_by(username='alta-sin-correo').first() is None


def test_invite_send_failure_still_creates_and_warns(app, logged_in_client, invites, monkeypatch):
    def _boom(_user: User) -> None:
        raise RuntimeError('SMTP caído')

    monkeypatch.setattr('utils.mail.send_invite_email', _boom)
    html = logged_in_client.post(
        '/admin/users/new', data=_form('alta-fallo-correo'), follow_redirects=True
    ).data.decode()

    assert 'pero no se ha podido enviar el email' in html
    with app.app_context():
        assert User.query.filter_by(username='alta-fallo-correo').one()


@pytest.mark.parametrize(
    ('extra', 'message'),
    [
        ({'username': 'ab'}, 'al menos 3 caracteres'),
        ({'email': 'sin-arroba'}, 'Introduce un email válido'),
        ({'password': 'corta', 'password2': 'corta'}, 'al menos 8 caracteres'),
        ({'password': 'Clave-segura-1', 'password2': 'Otra-clave-22'}, 'no coinciden'),
        ({'username': 'admin'}, 'nombre de usuario ya está en uso'),
    ],
)
def test_invalid_data_is_rejected(app, logged_in_client, invites, extra, message):
    data = {**_form('alta-invalida'), **extra}
    html = logged_in_client.post('/admin/users/new', data=data).data.decode()
    assert message in html
    with app.app_context():
        assert User.query.filter_by(email=data['email']).first() is None


def test_invite_email_link_lasts_72_hours(app, monkeypatch):
    sent: list[dict[str, object]] = []
    monkeypatch.setattr('utils.mail._enqueue_simple_email', lambda **kw: sent.append(kw))
    with app.test_request_context():
        user = User.create_user('invitado-real', 'invitado-real@example.com', 'x' * 20, is_approved=True)
        db.session.add(user)
        db.session.commit()
        from utils.mail import send_invite_email

        send_invite_email(user)
        expires = user.reset_token_expires.replace(tzinfo=timezone.utc)
        assert timedelta(hours=71) < expires - datetime.now(timezone.utc) <= timedelta(hours=72)
        assert f'/auth/reset-password/{user.reset_token}' in str(sent[0]['html'])
        assert sent[0]['recipients'] == ['invitado-real@example.com']
        assert 'Elegir contraseña' in str(sent[0]['html'])


def test_non_admin_cannot_create_users(app):
    with app.app_context():
        user = User.create_user('lector-normal', 'lector-normal@example.com', 'Clave-segura-1',
                                is_approved=True, is_active=True)
        db.session.add(user)
        db.session.commit()
    client = app.test_client()
    client.post('/auth/login', data={'username': 'lector-normal', 'password': 'Clave-segura-1'})
    assert client.get('/admin/users/new').status_code == 403
    assert client.post('/admin/users/new', data=_form('colado')).status_code == 403
