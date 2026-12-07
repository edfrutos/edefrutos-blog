"""Contrato de la capa de IA: peticiones, resultados, stream de texto y errores.

Las vistas dependen solo de este módulo (vía ``utils.ai``), nunca del SDK de
un proveedor concreto.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Generic, Literal, Protocol, TypeVar

from pydantic import BaseModel

Effort = Literal['low', 'medium', 'high', 'xhigh', 'max']
EFFORT_VALUES: tuple[Effort, ...] = ('low', 'medium', 'high', 'xhigh', 'max')

T = TypeVar('T', bound=BaseModel)


# ── Peticiones y resultados ──────────────────────────────────────────────────

@dataclass(frozen=True)
class TextRequest:
    """Petición de texto largo (borradores, reescrituras), servida en streaming."""

    system: str
    prompt: str
    operation_name: str
    max_tokens: int | None = None


@dataclass(frozen=True)
class StructuredRequest(Generic[T]):
    """Petición de respuesta estructurada validada contra un modelo Pydantic."""

    system: str
    prompt: str
    operation_name: str
    output_model: type[T]
    max_tokens: int | None = None


@dataclass(frozen=True)
class AIResult:
    """Metadatos de una llamada terminada (sin contenido)."""

    provider: str
    model: str
    stop_reason: str
    input_tokens: int
    output_tokens: int
    provider_request_id: str | None
    duration_ms: int


@dataclass(frozen=True)
class StructuredResult(Generic[T]):
    """Valor validado y metadatos de la llamada."""

    value: T
    result: AIResult


class ResultSink:
    """Recibe el ``AIResult`` que fija el proveedor al terminar un stream."""

    def __init__(self) -> None:
        self.result: AIResult | None = None


class TextStream:
    """Fragmentos de texto de una generación en curso.

    Se itera una sola vez. ``result`` solo está disponible cuando la iteración
    ha terminado sin error.

    Si la iteración termina en ``AIRefusalError`` o ``AITruncatedError``, el
    texto ya emitido está incompleto o rechazado y el consumidor debe
    descartarlo (no guardarlo).
    """

    def __init__(self, chunks: Iterator[str], sink: ResultSink) -> None:
        self._chunks = chunks
        self._sink = sink
        self._finished = False

    def __iter__(self) -> Iterator[str]:
        try:
            for chunk in self._chunks:
                yield chunk
            self._finished = True
        finally:
            if not self._finished:
                # Abandono o error: cierra ya el generador del proveedor para
                # que libere la conexión y registre la llamada.
                self.close()

    def close(self) -> None:
        """Abandona el stream (p. ej. el cliente cerró la conexión)."""
        close = getattr(self._chunks, 'close', None)
        if callable(close):
            close()

    @property
    def result(self) -> AIResult:
        if not self._finished or self._sink.result is None:
            raise RuntimeError('TextStream.result solo existe tras agotar el stream')
        return self._sink.result


class AIProvider(Protocol):
    """Puerta única de entrada a la IA."""

    name: str
    model: str

    def stream_text(self, request: TextRequest) -> TextStream:
        """Genera texto largo en streaming."""
        ...

    def generate_structured(self, request: StructuredRequest[T]) -> StructuredResult[T]:
        """Devuelve una respuesta validada contra ``request.output_model``."""
        ...


# ── Errores ──────────────────────────────────────────────────────────────────

class AIError(Exception):
    """Error de la capa de IA con mensaje apto para mostrar al administrador."""

    code = 'ai_error'
    default_message = 'La IA no ha podido completar la petición.'

    def __init__(self, user_message: str | None = None) -> None:
        self.user_message = user_message or self.default_message
        super().__init__(self.user_message)


class AIDisabledError(AIError):
    """La IA está desactivada o sin configurar."""

    code = 'disabled'

    REASON_MESSAGES: dict[str, str] = {
        'disabled': 'La IA está desactivada (AI_PROVIDER=none).',
        'missing_key': 'La IA no está configurada: falta ANTHROPIC_API_KEY.',
        'fake_not_allowed': 'El proveedor de pruebas no está permitido en este entorno.',
        'invalid_effort': 'La IA está desactivada: AI_EFFORT tiene un valor no válido.',
        'unknown_provider': 'La IA está desactivada: AI_PROVIDER tiene un valor no válido.',
        'sdk_missing': (
            'La IA está desactivada: falta el paquete anthropic '
            '(pip install -r requirements.txt).'
        ),
    }

    def __init__(self, reason: str) -> None:
        self.reason = reason
        super().__init__(
            self.REASON_MESSAGES.get(reason, 'La IA no está disponible.')
        )


class AIConfigError(AIError):
    """Credencial, permisos o modelo no válidos."""

    code = 'config'
    default_message = (
        'La IA no acepta la configuración actual (clave, permisos o modelo). '
        'Revisa las variables AI_* y ANTHROPIC_API_KEY.'
    )


class AIRateLimitError(AIError):
    """Límite de uso del proveedor alcanzado."""

    code = 'rate_limit'
    default_message = 'Se ha alcanzado el límite de uso de la IA. Inténtalo en unos minutos.'


class AIUnavailableError(AIError):
    """Proveedor caído, saturado, timeout o fallo de red."""

    code = 'unavailable'
    default_message = 'El servicio de IA no está disponible ahora mismo. Inténtalo más tarde.'


class AIRequestError(AIError):
    """El proveedor rechazó la petición por inválida."""

    code = 'bad_request'
    default_message = 'La petición a la IA no es válida (posiblemente el texto es demasiado largo).'


class AIRefusalError(AIError):
    """El modelo se negó a responder."""

    code = 'refusal'
    default_message = 'La IA ha rechazado esta petición. Reformula el tema o las instrucciones.'

    def __init__(self, category: str | None = None) -> None:
        self.category = category
        super().__init__()


class AITruncatedError(AIError):
    """La respuesta se cortó por límite de tokens o de contexto."""

    code = 'truncated'
    default_message = 'La respuesta de la IA quedó incompleta. Pide un texto más corto.'


class AIInvalidOutputError(AIError):
    """La respuesta estructurada no se pudo validar."""

    code = 'invalid_output'
    default_message = 'La IA devolvió una respuesta con un formato inesperado. Inténtalo de nuevo.'
