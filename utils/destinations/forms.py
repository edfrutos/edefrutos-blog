"""Validación del formulario de destinos (sin Flask)."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal

from utils.destinations.net import UnsafeURLError, validate_base_url

DefaultStatus = Literal['draft', 'publish']
AIProviderOverride = Literal['', 'anthropic', 'none']

DEFAULT_STATUSES: dict[DefaultStatus, str] = {
    'draft': 'Borrador (recomendado)',
    'publish': 'Publicada',
}
AI_PROVIDER_OVERRIDES: dict[AIProviderOverride, str] = {
    '': 'La configuración global del blog',
    'anthropic': 'Anthropic',
    'none': 'Sin IA para este destino',
}

NAME_MAX = 100
USERNAME_MAX = 100
APP_PASSWORD_MAX = 200
AI_MODEL_MAX = 100
_MODEL_RE = re.compile(r'^[A-Za-z0-9._:\-]+$')

# Nombre del campo de la contraseña de aplicación (también se filtra en Sentry)
APP_PASSWORD_FIELD = 'app_password'


@dataclass(frozen=True)
class DestinationData:
    """Datos validados. ``app_password`` es ``None`` si se conserva la guardada."""

    name: str
    base_url: str
    username: str
    app_password: str | None
    default_status: DefaultStatus = 'draft'
    is_active: bool = True
    ai_provider: str | None = None
    ai_model: str | None = None


def _status(value: str) -> DefaultStatus | None:
    for status in DEFAULT_STATUSES:
        if status == value:
            return status
    return None


def _provider(value: str) -> AIProviderOverride | None:
    for provider in AI_PROVIDER_OVERRIDES:
        if provider == value:
            return provider
    return None


def parse_destination_form(
    form: Mapping[str, str], *, has_saved_password: bool
) -> DestinationData | list[str]:
    """Valida el formulario. En edición, la contraseña vacía conserva la guardada."""
    name = form.get('name', '').strip()
    raw_url = form.get('base_url', '')
    username = form.get('username', '').strip()
    app_password = form.get(APP_PASSWORD_FIELD, '').strip()
    status = _status(form.get('default_status', 'draft').strip() or 'draft')
    provider = _provider(form.get('ai_provider', '').strip())
    ai_model = form.get('ai_model', '').strip()

    errors: list[str] = []
    if not name:
        errors.append('El nombre es obligatorio.')
    elif len(name) > NAME_MAX:
        errors.append(f'El nombre no puede superar {NAME_MAX} caracteres.')

    base_url = ''
    try:
        base_url = validate_base_url(raw_url)
    except UnsafeURLError as exc:
        errors.append(exc.message)

    if not username:
        errors.append('El usuario de WordPress es obligatorio.')
    elif len(username) > USERNAME_MAX:
        errors.append(f'El usuario no puede superar {USERNAME_MAX} caracteres.')

    if not app_password and not has_saved_password:
        errors.append('La contraseña de aplicación es obligatoria.')
    elif len(app_password) > APP_PASSWORD_MAX:
        errors.append('La contraseña de aplicación es demasiado larga.')

    if status is None:
        errors.append('El estado por defecto no es válido.')
    if provider is None:
        errors.append('El proveedor de IA elegido no es válido.')
    if ai_model and (len(ai_model) > AI_MODEL_MAX or not _MODEL_RE.match(ai_model)):
        errors.append('El modelo de IA solo puede tener letras, números, puntos, guiones y dos puntos.')

    if errors or status is None or provider is None:
        return errors
    return DestinationData(
        name=name,
        base_url=base_url,
        username=username,
        app_password=app_password or None,
        default_status=status,
        is_active=form.get('is_active') == 'on',
        ai_provider=provider or None,
        ai_model=ai_model or None,
    )
