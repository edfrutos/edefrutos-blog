"""Destinos externos en el admin: listado, alta, edición, prueba de conexión y borrado (DEST-01..04).

Mismo blueprint que el resto del admin (``admin.destinations`` …). La contraseña de
aplicación solo se recibe: nunca se pinta en HTML, ni se registra, ni sale en JSON.
"""

from __future__ import annotations

from typing import cast

import structlog
from flask import flash, redirect, render_template, request, url_for
from flask.typing import ResponseReturnValue

from models import db
from models.destination import Destination
from utils.destinations.app import get_cipher_status, get_http_client
from utils.destinations.crypto import CredentialCipher, CredentialError
from utils.destinations.forms import (
    AI_PROVIDER_OVERRIDES,
    APP_PASSWORD_FIELD,
    DEFAULT_STATUSES,
    DestinationData,
    parse_destination_form,
)
from utils.destinations.wordpress import WordPressClient
from views.admin import admin_bp, admin_required

logger = structlog.get_logger(__name__)

_FORM_FIELDS = ('name', 'base_url', 'username', 'default_status', 'ai_provider', 'ai_model')


def _get_destination(destination_id: int) -> Destination:
    return cast(Destination, Destination.query.get_or_404(destination_id))


def _form_values(destination: Destination | None) -> dict[str, str]:
    """Valores para repintar el formulario. Nunca incluye la contraseña de aplicación."""
    if request.method == 'POST':
        values = {key: request.form.get(key, '') for key in _FORM_FIELDS}
        values['is_active'] = 'on' if request.form.get('is_active') == 'on' else ''
        return values
    if destination is None:
        return {'default_status': 'draft', 'is_active': 'on'}
    return {
        'name': destination.name,
        'base_url': destination.base_url,
        'username': destination.username,
        'default_status': destination.default_status,
        'is_active': 'on' if destination.is_active else '',
        'ai_provider': destination.ai_provider or '',
        'ai_model': destination.ai_model or '',
    }


def _render_form(destination: Destination | None, status: int = 200) -> ResponseReturnValue:
    return render_template(
        'admin/destination_form.html',
        destination=destination,
        form=_form_values(destination),
        statuses=DEFAULT_STATUSES,
        ai_providers=AI_PROVIDER_OVERRIDES,
        password_field=APP_PASSWORD_FIELD,
        disabled_message=get_cipher_status().disabled_message,
    ), status


def _name_taken(name: str, exclude_id: int | None) -> bool:
    existing = cast(Destination | None, Destination.query.filter_by(name=name).first())
    return existing is not None and existing.id != exclude_id


def _apply(destination: Destination, data: DestinationData, cipher: CredentialCipher) -> None:
    destination.name = data.name
    destination.base_url = data.base_url
    destination.username = data.username
    destination.default_status = data.default_status
    destination.is_active = data.is_active
    destination.ai_provider = data.ai_provider
    destination.ai_model = data.ai_model
    if data.app_password is not None:
        destination.credential_encrypted = cipher.encrypt(data.app_password)


def _save(destination: Destination | None) -> ResponseReturnValue:
    cipher = get_cipher_status().cipher
    if cipher is None:
        flash(get_cipher_status().disabled_message or 'Los destinos están desactivados.', 'error')
        return _render_form(destination, 503)

    data = parse_destination_form(request.form, has_saved_password=destination is not None)
    if isinstance(data, list):
        for error in data:
            flash(error, 'error')
        return _render_form(destination, 400)
    if _name_taken(data.name, destination.id if destination else None):
        flash('Ya existe un destino con ese nombre.', 'error')
        return _render_form(destination, 400)

    if destination is None:
        # La contraseña es obligatoria en el alta (parse_destination_form); _apply la cifra
        destination = Destination(
            name=data.name, base_url=data.base_url, username=data.username, credential_encrypted='',
        )
        _apply(destination, data, cipher)
        db.session.add(destination)
        action = 'creado'
    else:
        base_changed = (destination.base_url, destination.username) != (data.base_url, data.username)
        _apply(destination, data, cipher)
        if base_changed or data.app_password is not None:
            destination.last_check_at = None
            destination.last_check_code = None
            destination.last_check_message = None
        action = 'actualizado'
    db.session.commit()
    logger.info('destination_saved', destination_id=destination.id, action=action)
    flash(f'Destino "{destination.name}" {action}. Prueba la conexión para comprobarlo.', 'success')
    return redirect(url_for('admin.destinations'))


# ── Rutas ────────────────────────────────────────────────────────────────────

@admin_bp.route('/destinations')
@admin_required
def destinations() -> ResponseReturnValue:
    items = cast(list[Destination], Destination.query.order_by(Destination.name).all())
    return render_template(
        'admin/destinations.html',
        destinations=items,
        statuses=DEFAULT_STATUSES,
        disabled_message=get_cipher_status().disabled_message,
    )


@admin_bp.route('/destinations/new', methods=['GET', 'POST'])
@admin_required
def destination_new() -> ResponseReturnValue:
    if request.method == 'POST':
        return _save(None)
    return _render_form(None)


@admin_bp.route('/destinations/<int:destination_id>/edit', methods=['GET', 'POST'])
@admin_required
def destination_edit(destination_id: int) -> ResponseReturnValue:
    destination = _get_destination(destination_id)
    if request.method == 'POST':
        return _save(destination)
    return _render_form(destination)


@admin_bp.route('/destinations/<int:destination_id>/test', methods=['POST'])
@admin_required
def destination_test(destination_id: int) -> ResponseReturnValue:
    """Probar conexión: autentica contra WordPress sin crear contenido."""
    destination = _get_destination(destination_id)
    status = get_cipher_status()
    if status.cipher is None:
        flash(status.disabled_message or 'Los destinos están desactivados.', 'error')
        return redirect(url_for('admin.destinations'))

    try:
        app_password = status.cipher.decrypt(destination.credential_encrypted)
    except CredentialError as exc:
        destination.record_check('credential_unreadable', exc.message)
        db.session.commit()
        flash(exc.message, 'error')
        return redirect(url_for('admin.destination_edit', destination_id=destination.id))

    client = WordPressClient(get_http_client(), destination.base_url, destination.username, app_password)
    result = client.check_connection(needs_publish=destination.default_status == 'publish')
    destination.record_check(result.code, result.message)
    db.session.commit()
    logger.info('destination_checked', destination_id=destination.id, code=result.code)
    flash(f'{destination.name}: {result.message}', 'success' if result.ok else 'error')
    return redirect(url_for('admin.destinations'))


@admin_bp.route('/destinations/<int:destination_id>/delete', methods=['POST'])
@admin_required
def destination_delete(destination_id: int) -> ResponseReturnValue:
    destination = _get_destination(destination_id)
    name = destination.name
    db.session.delete(destination)
    db.session.commit()
    logger.info('destination_deleted', destination_id=destination_id)
    flash(f'Destino "{name}" eliminado.', 'success')
    return redirect(url_for('admin.destinations'))
