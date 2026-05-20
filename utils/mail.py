"""Envío de correo con Flask-Mail: cola en hilo y comprobación de configuración."""
import smtplib
import ssl
import threading
from datetime import datetime, timezone
from typing import Any

from flask import current_app, url_for, render_template
from flask_mail import Mail, Message
from models.user import User


def _mail() -> Mail:
    return current_app.extensions['mail']


def _default_sender() -> str | None:
    return current_app.config.get('MAIL_DEFAULT_SENDER') or current_app.config.get('MAIL_USERNAME')


def _log_mail_error(context: str, recipients: list[str], error: Exception) -> None:
    """Registra fallos de envío sin silenciar la excepción en logs (EMAIL-06)."""
    current_app.logger.error(
        f"Error enviando email ({context}) a {recipients}: {error}",
        exc_info=current_app.config.get('DEBUG'),
    )


def enqueue_message(msg: Message, *, context: str = 'email') -> None:
    """
    Encola un Message para envío SMTP en hilo secundario (EMAIL-04).
    No bloquea la petición HTTP que lo invocó.
    """
    if not msg.sender:
        msg.sender = _default_sender()

    app = current_app._get_current_object()

    def _worker() -> None:
        with app.app_context():
            try:
                _mail().send(msg)
            except Exception as e:
                recipients = list(getattr(msg, 'recipients', []) or [])
                _log_mail_error(context, recipients, e)

    threading.Thread(target=_worker, daemon=True).start()


def _enqueue_simple_email(
    *,
    subject: str,
    recipients: list[str],
    html: str,
    text: str | None = None,
    context: str,
    reply_to: str | None = None,
) -> None:
    """Construye Message y lo encola."""
    msg = Message(
        subject=subject,
        recipients=recipients,
        sender=_default_sender(),
        html=html,
        body=text or '',
        reply_to=reply_to,
    )
    enqueue_message(msg, context=context)


def mail_config_status(*, smtp_probe: bool = False) -> dict[str, Any]:
    """
    Estado de configuración de correo para health checks (EMAIL-05).
    Con smtp_probe=True intenta login SMTP (puede tardar ~2-10s).
    """
    cfg = current_app.config
    username = cfg.get('MAIL_USERNAME')
    password = cfg.get('MAIL_PASSWORD')
    sender = cfg.get('MAIL_DEFAULT_SENDER') or username
    admin = cfg.get('ADMIN_EMAIL')
    configured = bool(username and password and sender)

    result: dict[str, Any] = {
        'configured': configured,
        'admin_email_set': bool(admin),
        'server': cfg.get('MAIL_SERVER'),
        'port': cfg.get('MAIL_PORT'),
        'use_tls': cfg.get('MAIL_USE_TLS'),
    }

    if not configured:
        missing = []
        if not username:
            missing.append('MAIL_USERNAME')
        if not password:
            missing.append('MAIL_PASSWORD')
        if not sender:
            missing.append('MAIL_DEFAULT_SENDER')
        result['missing'] = missing
        return result

    if smtp_probe:
        server = cfg.get('MAIL_SERVER', 'smtp.gmail.com')
        port = int(cfg.get('MAIL_PORT') or 587)
        use_tls = cfg.get('MAIL_USE_TLS', True)
        try:
            if use_tls:
                with smtplib.SMTP(server, port, timeout=10) as smtp:
                    smtp.starttls(context=ssl.create_default_context())
                    smtp.login(str(username), str(password))
            else:
                with smtplib.SMTP_SSL(server, port, timeout=10) as smtp:
                    smtp.login(str(username), str(password))
            result['smtp'] = 'ok'
        except Exception as e:
            result['smtp'] = 'error'
            result['smtp_error'] = str(e)[:300]

    return result


# ── Emails de registro / aprobación ─────────────────────────────────────────

def send_approval_pending_email(user: User) -> None:
    """Notifica a todos los admins que hay un registro pendiente de aprobación."""
    admins = User.query.filter_by(is_admin=True, is_active=True).all()
    if not admins:
        return

    admin_url = url_for('admin.users', _external=True)
    html = render_template(
        'email/approval_pending.html',
        user=user,
        admin_url=admin_url,
    )
    _enqueue_simple_email(
        subject=f'[Blog] Nuevo registro pendiente: {user.username}',
        recipients=[a.email for a in admins],
        html=html,
        text=f'Nuevo usuario registrado: {user.username} ({user.email})\nAprobar en: {admin_url}',
        context='approval_pending',
    )


def send_approved_email(user: User) -> None:
    """Notifica al usuario que su cuenta ha sido aprobada."""
    login_url = url_for('auth.login', _external=True)
    html = render_template(
        'email/approved.html',
        user=user,
        login_url=login_url,
    )
    _enqueue_simple_email(
        subject='[Blog] Tu cuenta ha sido aprobada',
        recipients=[user.email],
        html=html,
        text=f'Hola {user.full_name},\n\nTu cuenta ha sido aprobada. Ya puedes iniciar sesión en: {login_url}',
        context='account_approved',
    )


def send_rejected_email(user: User) -> None:
    """Notifica al usuario que su solicitud ha sido rechazada."""
    html = render_template('email/rejected.html', user=user)
    _enqueue_simple_email(
        subject='[Blog] Solicitud de cuenta no aprobada',
        recipients=[user.email],
        html=html,
        text=f'Hola {user.full_name},\n\nLamentablemente tu solicitud de acceso no ha sido aprobada.',
        context='account_rejected',
    )


# ── Email de recuperación de contraseña ─────────────────────────────────────

def send_reset_email(user: User) -> None:
    """Genera token, persiste en BD y encola email de recuperación (EMAIL-02, EMAIL-04)."""
    from models import db

    token = user.generate_reset_token()
    db.session.commit()

    reset_url = url_for('auth.reset_password', token=token, _external=True)
    html = render_template(
        'email/reset_password.html',
        user=user,
        reset_url=reset_url,
    )
    _enqueue_simple_email(
        subject='[Blog] Recuperación de contraseña',
        recipients=[user.email],
        html=html,
        text=(
            f'Hola {user.full_name},\n\n'
            f'Restablece tu contraseña en: {reset_url}\n\n'
            'Este enlace expira en 1 hora.'
        ),
        context='password_reset',
    )


# ── Email de contacto público ─────────────────────────────────────────────────

def enqueue_contact_email_to_admin(
    *,
    name: str,
    email: str,
    subject: str,
    message: str,
) -> None:
    """
    Encola email al admin con recipients=[ADMIN_EMAIL] (EMAIL-03).
    Si ADMIN_EMAIL no está configurado, registra error y retorna sin lanzar.
    """
    admin = current_app.config.get('ADMIN_EMAIL')
    if not admin:
        current_app.logger.error(
            'ADMIN_EMAIL no configurado; no se puede enviar mensaje de contacto'
        )
        return

    timestamp = datetime.now(timezone.utc).strftime('%d/%m/%Y %H:%M UTC')
    html = render_template(
        'email/contact.html',
        name=name,
        email=email,
        subject=subject,
        message=message,
        timestamp=timestamp,
    )
    text = render_template(
        'email/contact.txt',
        name=name,
        email=email,
        subject=subject,
        message=message,
        timestamp=timestamp,
    )
    msg = Message(
        subject=f'[Contacto] {subject}',
        recipients=[admin],
        sender=_default_sender(),
        reply_to=email,
        html=html,
        body=text,
    )
    enqueue_message(msg, context='contact_form')
