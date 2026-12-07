"""Lectura y validación de la configuración AI_* (nunca tumba la app)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

import structlog

from utils.ai.base import EFFORT_VALUES, Effort


def _warn(event: str, **fields: object) -> None:
    # Logger obtenido en cada aviso (ver utils/ai/call_log.py).
    log: structlog.stdlib.BoundLogger = structlog.get_logger('ai')
    log.warning(event, **fields)

PROVIDERS = ('anthropic', 'none', 'fake')
DEFAULT_MODEL = 'claude-opus-5-5'
DEFAULT_EFFORT: Effort = 'medium'
DEFAULT_TIMEOUT = 120.0
DEFAULT_MAX_RETRIES = 2
DEFAULT_MAX_TOKENS_TEXT = 64000
DEFAULT_MAX_TOKENS_STRUCTURED = 16000


@dataclass(frozen=True)
class AISettings:
    """Configuración de IA ya validada. ``disabled_reason`` None = utilizable."""

    provider: str
    model: str
    effort: Effort
    api_key: str | None = field(default=None, repr=False)
    timeout: float = DEFAULT_TIMEOUT
    max_retries: int = DEFAULT_MAX_RETRIES
    fallbacks: bool = True
    max_tokens_text: int = DEFAULT_MAX_TOKENS_TEXT
    max_tokens_structured: int = DEFAULT_MAX_TOKENS_STRUCTURED
    disabled_reason: str | None = None


def _as_str(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _as_bool(value: Any, default: bool) -> bool:
    text = _as_str(value)
    if text is None:
        return default
    return text.lower() in ('true', 'on', '1', 'yes')


def _as_positive(value: Any, default: float, name: str) -> float:
    text = _as_str(value)
    if text is None:
        return default
    try:
        number = float(text)
    except ValueError:
        number = -1.0
    if number <= 0:
        _warn('ai.config_invalid_value', variable=name, using=default)
        return default
    return number


def _as_effort(value: Any) -> Effort | None:
    text = (_as_str(value) or DEFAULT_EFFORT).lower()
    for effort in EFFORT_VALUES:
        if effort == text:
            return effort
    return None


def load_ai_settings(config: Mapping[str, Any], *, allow_fake: bool) -> AISettings:
    """Construye ``AISettings`` desde ``app.config``; los errores desactivan la IA."""
    provider = (_as_str(config.get('AI_PROVIDER')) or 'anthropic').lower()
    model = _as_str(config.get('AI_MODEL')) or DEFAULT_MODEL
    api_key = _as_str(config.get('ANTHROPIC_API_KEY'))
    effort = _as_effort(config.get('AI_EFFORT'))

    reason: str | None = None
    if provider not in PROVIDERS:
        reason = 'unknown_provider'
    elif provider == 'none':
        reason = 'disabled'
    elif effort is None:
        reason = 'invalid_effort'
    elif provider == 'fake' and not allow_fake:
        reason = 'fake_not_allowed'
    elif provider == 'anthropic' and api_key is None:
        reason = 'missing_key'

    if reason in ('unknown_provider', 'invalid_effort', 'fake_not_allowed'):
        _warn('ai.disabled', reason=reason)

    return AISettings(
        provider=provider,
        model=model,
        effort=effort or DEFAULT_EFFORT,
        api_key=api_key,
        timeout=_as_positive(config.get('AI_TIMEOUT'), DEFAULT_TIMEOUT, 'AI_TIMEOUT'),
        max_retries=_max_retries(config.get('AI_MAX_RETRIES')),
        fallbacks=_as_bool(config.get('AI_FALLBACKS'), True),
        max_tokens_text=int(_as_positive(
            config.get('AI_MAX_TOKENS_TEXT'), DEFAULT_MAX_TOKENS_TEXT, 'AI_MAX_TOKENS_TEXT'
        )),
        max_tokens_structured=int(_as_positive(
            config.get('AI_MAX_TOKENS_STRUCTURED'),
            DEFAULT_MAX_TOKENS_STRUCTURED,
            'AI_MAX_TOKENS_STRUCTURED',
        )),
        disabled_reason=reason,
    )


def _max_retries(value: Any) -> int:
    text = _as_str(value)
    if text is None:
        return DEFAULT_MAX_RETRIES
    try:
        number = int(text)
    except ValueError:
        number = -1
    if number < 0:
        _warn('ai.config_invalid_value', variable='AI_MAX_RETRIES', using=DEFAULT_MAX_RETRIES)
        return DEFAULT_MAX_RETRIES
    return number


def ai_status(settings: AISettings) -> dict[str, Any]:
    """Estado de la IA para /health. Nunca incluye la clave."""
    status: dict[str, Any] = {
        'configured': settings.disabled_reason is None,
        'provider': settings.provider,
        'model': settings.model,
    }
    if settings.disabled_reason is not None:
        status['reason'] = settings.disabled_reason
    return status
