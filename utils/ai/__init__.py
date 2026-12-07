"""Capa de IA: punto de entrada único para las vistas.

Uso desde una vista::

    from utils.ai import AIError, TextRequest, get_ai_provider

    try:
        stream = get_ai_provider().stream_text(TextRequest(...))
    except AIError as exc:
        flash(exc.user_message, 'error')
"""

from __future__ import annotations

from typing import cast

from flask import Flask, current_app

from utils.ai.base import (
    EFFORT_VALUES,
    AIConfigError,
    AIDisabledError,
    AIError,
    AIInvalidOutputError,
    AIProvider,
    AIRateLimitError,
    AIRefusalError,
    AIRequestError,
    AIResult,
    AITruncatedError,
    AIUnavailableError,
    Effort,
    StructuredRequest,
    StructuredResult,
    T,
    TextRequest,
    TextStream,
)
from utils.ai.config import AISettings, ai_status, load_ai_settings

__all__ = [
    'EFFORT_VALUES',
    'AIConfigError',
    'AIDisabledError',
    'AIError',
    'AIInvalidOutputError',
    'AIProvider',
    'AIRateLimitError',
    'AIRefusalError',
    'AIRequestError',
    'AIResult',
    'AISettings',
    'AITruncatedError',
    'AIUnavailableError',
    'Effort',
    'NullProvider',
    'StructuredRequest',
    'StructuredResult',
    'TextRequest',
    'TextStream',
    'ai_status',
    'get_ai_provider',
    'get_ai_settings',
    'init_ai',
]

_PROVIDER_KEY = 'ai_provider'
_SETTINGS_KEY = 'ai_settings'


class NullProvider:
    """Proveedor de una IA desactivada: toda operación lanza AIDisabledError."""

    name = 'none'

    def __init__(self, reason: str, model: str = '') -> None:
        self.reason = reason
        self.model = model

    def stream_text(self, request: TextRequest) -> TextStream:
        raise AIDisabledError(self.reason)

    def generate_structured(self, request: StructuredRequest[T]) -> StructuredResult[T]:
        raise AIDisabledError(self.reason)


def _build_provider(settings: AISettings) -> AIProvider:
    if settings.disabled_reason is not None:
        return NullProvider(settings.disabled_reason, settings.model)
    if settings.provider == 'fake':
        from utils.ai.fake import FakeProvider

        return FakeProvider(model=settings.model, effort=settings.effort)
    # 'anthropic' con clave: AnthropicProvider llega en el plan 43-02.
    return NullProvider('not_implemented', settings.model)


def init_ai(app: Flask, *, allow_fake: bool) -> AISettings:
    """Lee AI_* de app.config y registra el proveedor. Idempotente (reconfigurable en tests)."""
    settings = load_ai_settings(app.config, allow_fake=allow_fake)
    if settings.disabled_reason is None and settings.provider == 'anthropic':
        # Sin implementación todavía: se refleja como no configurada.
        settings = _with_reason(settings, 'not_implemented')
    app.extensions[_SETTINGS_KEY] = settings
    app.extensions[_PROVIDER_KEY] = _build_provider(settings)
    return settings


def _with_reason(settings: AISettings, reason: str) -> AISettings:
    from dataclasses import replace

    return replace(settings, disabled_reason=reason)


def get_ai_provider() -> AIProvider:
    """Proveedor activo de la app actual (NullProvider si la IA está desactivada)."""
    provider = current_app.extensions.get(_PROVIDER_KEY)
    if provider is None:
        return NullProvider('disabled')
    return cast(AIProvider, provider)


def get_ai_settings() -> AISettings | None:
    """Configuración de IA validada de la app actual."""
    return cast('AISettings | None', current_app.extensions.get(_SETTINGS_KEY))
