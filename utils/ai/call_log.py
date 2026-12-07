"""Registro estructurado de cada llamada a la IA (AI-05).

La firma no acepta contenido: el prompt, la salida y la clave no pueden
llegar al log por construcción.
"""

from __future__ import annotations

import structlog

from utils.logging_config import get_request_id


def _logger() -> structlog.stdlib.BoundLogger:
    # Sin caché a nivel de módulo: con cache_logger_on_first_use=True un proxy
    # compartido quedaría fijado a la primera configuración (p. ej. capture_logs).
    return structlog.get_logger('ai')


def log_ai_call(
    *,
    operation: str,
    provider: str,
    model: str,
    effort: str,
    outcome: str,
    stop_reason: str | None,
    input_tokens: int | None,
    output_tokens: int | None,
    duration_ms: int,
    provider_request_id: str | None,
) -> None:
    """Emite el evento ``ai.call``; ``outcome`` es 'ok', 'cancelled' o el code del error."""
    log = _logger()
    event = log.info if outcome in ('ok', 'cancelled') else log.warning
    event(
        'ai.call',
        operation=operation,
        provider=provider,
        model=model,
        effort=effort,
        outcome=outcome,
        stop_reason=stop_reason,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        duration_ms=duration_ms,
        provider_request_id=provider_request_id,
        request_id=get_request_id(),
    )
