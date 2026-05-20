import threading
from datetime import datetime, timezone

from flask import current_app, url_for, render_template
from flask_mail import Mail, Message
from models.user import User


def _mail() -> Mail:
    return current_app.extensions['mail']


def _send(subject: str, recipients: list[str], html: str, text: str | None = None) -> None:
    """Envía un email. Si falla, loguea el error sin romper el flujo."""
    try:
        msg = Message(
            subject=subject,
            recipients=recipients,
            html=html,
            body=text or '',
        )
        _mail().send(msg)
    except Exception as e:
        current_app.logger.error(f"Error enviando email a {recipients}: {e}")


# ── Emails de registro / aprobación ─────────────────────────────────────────

def send_approval_pending_email(user: User) -> None:
    """Notifica a todos los admins que hay un registro pendiente de aprobación."""
    from models.user import User
    admins = User.query.filter_by(is_admin=True, is_active=True).all()
    if not admins:
        return

    admin_url = url_for('admin.users', _external=True)
    html = render_template(
        'email/approval_pending.html',
        user=user,
        admin_url=admin_url,
    )
    recipients = [a.email for a in admins]
    _send(
        subject=f'[Blog] Nuevo registro pendiente: {user.username}',
        recipients=recipients,
        html=html,
        text=f'Nuevo usuario registrado: {user.username} ({user.email})\nAprobar en: {admin_url}',
    )


def send_approved_email(user: User) -> None:
    """Notifica al usuario que su cuenta ha sido aprobada."""
    login_url = url_for('auth.login', _external=True)
    html = render_template(
        'email/approved.html',
        user=user,
        login_url=login_url,
    )
    _send(
        subject='[Blog] Tu cuenta ha sido aprobada',
        recipients=[user.email],
        html=html,
        text=f'Hola {user.full_name},\n\nTu cuenta ha sido aprobada. Ya puedes iniciar sesión en: {login_url}',
    )


def send_rejected_email(user: User) -> None:
    """Notifica al usuario que su solicitud ha sido rechazada."""
    html = render_template('email/rejected.html', user=user)
    _send(
        subject='[Blog] Solicitud de cuenta no aprobada',
        recipients=[user.email],
        html=html,
        text=f'Hola {user.full_name},\n\nLamentablemente tu solicitud de acceso no ha sido aprobada.',
    )


# ── Email de recuperación de contraseña ─────────────────────────────────────

def send_reset_email(user: User) -> None:
    """Genera token y envía email de recuperación de contraseña."""
    from models import db
    token = user.generate_reset_token()
    db.session.commit()

    reset_url = url_for('auth.reset_password', token=token, _external=True)
    html = render_template(
        'email/reset_password.html',
        user=user,
        reset_url=reset_url,
    )
    _send(
        subject='[Blog] Recuperación de contraseña',
        recipients=[user.email],
        html=html,
        text=f'Hola {user.full_name},\n\nRestablece tu contraseña en: {reset_url}\n\nEste enlace expira en 1 hora.',
    )


# ── Email de contacto público ─────────────────────────────────────────────────

def _send_message_in_thread(app, msg: Message) -> None:
    """Envía un Message en hilo secundario con app context."""
    def _worker() -> None:
        with app.app_context():
            try:
                _mail().send(msg)
            except Exception as e:
                recipients = getattr(msg, 'recipients', [])
                current_app.logger.error(
                    f"Error enviando email de contacto a {recipients}: {e}"
                )

    thread = threading.Thread(target=_worker, daemon=True)
    thread.start()


def enqueue_contact_email_to_admin(
    *,
    name: str,
    email: str,
    subject: str,
    message: str,
) -> None:
    """
    Encola email al admin con recipients=[ADMIN_EMAIL] en hilo secundario.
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
        reply_to=email,
        html=html,
        body=text,
    )
    app = current_app._get_current_object()
    _send_message_in_thread(app, msg)
