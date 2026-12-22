"""Envío de correo con Flask-Mail: cola en hilo y comprobación de configuración."""
import smtplib
import ssl
import threading
from datetime import datetime, timezone
from typing import Any, cast

import structlog
from flask import Flask, current_app, render_template, url_for
from flask_mail import Mail, Message
from models.user import User
from utils.url_helpers import absolute_url

logger = structlog.get_logger(__name__)


def _flask_app() -> Flask:
    """App real detrás del proxy `current_app` (tipado para cola en hilo)."""
    # LocalProxy expone _get_current_object en runtime; sin stub global de flask
    return cast(Flask, getattr(current_app, '_get_current_object')())


def _app_config() -> dict[str, Any]:
    return _flask_app().config


def _cfg_str(key: str) -> str | None:
    raw = _app_config().get(key)
    if raw is None:
        return None
    return str(raw)


def _cfg_bool(key: str, default: bool = False) -> bool:
    return bool(_app_config().get(key, default))


def _mail() -> Mail:
    mail_ext = _flask_app().extensions.get('mail')
    if not isinstance(mail_ext, Mail):
        raise RuntimeError('Extensión Flask-Mail no inicializada')
    return mail_ext


def _default_sender() -> str | None:
    return _cfg_str('MAIL_DEFAULT_SENDER') or _cfg_str('MAIL_USERNAME')


def _log_mail_error(context: str, recipients: list[str], error: Exception) -> None:
    """Registra fallos de envío sin silenciar la excepción en logs (EMAIL-06)."""
    logger.error(
        "mail_send_failed",
        context=context,
        recipients_count=len(recipients),
        error=str(error),
        exc_info=_cfg_bool('DEBUG'),
    )


def enqueue_message(msg: Message, *, context: str = 'email') -> None:
    """
    Encola un Message para envío SMTP en hilo secundario (EMAIL-04).
    No bloquea la petición HTTP que lo invocó.
    """
    if not msg.sender:
        msg.sender = _default_sender()

    app = _flask_app()

    def _worker() -> None:
        with app.app_context():
            try:
                _mail().send(msg)
            except Exception as e:
                recipients = list(msg.recipients or [])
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
    cfg = _app_config()
    username = _cfg_str('MAIL_USERNAME')
    password = _cfg_str('MAIL_PASSWORD')
    sender = _cfg_str('MAIL_DEFAULT_SENDER') or username
    admin = cfg.get('ADMIN_EMAIL')
    configured = bool(username and password and sender)

    result: dict[str, Any] = {
        'configured': configured,
        'admin_email_set': bool(admin),
        'server': cfg.get('MAIL_SERVER'),
        'port': cfg.get('MAIL_PORT'),
        'use_tls': cfg.get('MAIL_USE_TLS'),
        'use_ssl': cfg.get('MAIL_USE_SSL', False),
    }

    if not configured:
        missing: list[str] = []
        if not username:
            missing.append('MAIL_USERNAME')
        if not password:
            missing.append('MAIL_PASSWORD')
        if not sender:
            missing.append('MAIL_DEFAULT_SENDER')
        result['missing'] = missing
        return result

    if smtp_probe:
        if not username or not password:
            result['smtp'] = 'error'
            result['smtp_error'] = 'MAIL_USERNAME o MAIL_PASSWORD no configurados'
            return result

        smtp_user = username
        smtp_pass = password
        server = str(cfg.get('MAIL_SERVER', 'smtp.gmail.com'))
        port = int(cfg.get('MAIL_PORT') or 587)
        use_ssl = bool(cfg.get('MAIL_USE_SSL', False))
        use_tls = bool(cfg.get('MAIL_USE_TLS', True))
        context = ssl.create_default_context()
        try:
            # Mismo orden que Flask-Mail: SSL implícito manda sobre STARTTLS.
            if use_ssl:
                with smtplib.SMTP_SSL(
                    server, port, timeout=10, context=context
                ) as smtp:
                    smtp.login(smtp_user, smtp_pass)
            else:
                with smtplib.SMTP(server, port, timeout=10) as smtp:
                    if use_tls:
                        smtp.starttls(context=context)
                    smtp.login(smtp_user, smtp_pass)
            result['smtp'] = 'ok'
        except Exception as e:
            result['smtp'] = 'error'
            result['smtp_error'] = str(e)[:300]

    return result


# ── Emails de registro / aprobación ─────────────────────────────────────────

def send_approval_pending_email(user: User) -> None:
    """Notifica a todos los admins que hay un registro pendiente de aprobación."""
    admins = cast(
        list[User],
        User.query.filter_by(is_admin=True, is_active=True).all(),
    )
    if not admins:
        return

    admin_url = absolute_url(url_for('admin.users'))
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
    login_url = absolute_url(url_for('auth.login'))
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

    reset_url = absolute_url(url_for('auth.reset_password', token=token))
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


INVITE_HOURS = 72


def send_invite_email(user: User) -> None:
    """Encola el aviso de cuenta creada por un admin, con enlace para elegir contraseña."""
    from models import db

    token = user.generate_reset_token(hours=INVITE_HOURS)
    db.session.commit()

    invite_url = absolute_url(url_for('auth.reset_password', token=token))
    html = render_template('email/invite.html', user=user, invite_url=invite_url, hours=INVITE_HOURS)
    _enqueue_simple_email(
        subject='[Blog] Te han creado una cuenta',
        recipients=[user.email],
        html=html,
        text=(
            f'Hola {user.full_name},\n\n'
            f'Un administrador te ha creado una cuenta con el usuario «{user.username}».\n'
            f'Elige tu contraseña en: {invite_url}\n\n'
            f'Este enlace expira en {INVITE_HOURS} horas.'
        ),
        context='user_invite',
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
    admin_raw = _app_config().get('ADMIN_EMAIL')
    if not admin_raw:
        logger.error("admin_email_not_configured", feature="contact_form")
        return

    admin = str(admin_raw)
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
