"""Proveedor de IA sobre el SDK oficial ``anthropic`` 2.x (AI-02).

- Texto largo: ``client.beta.messages.stream`` (streaming).
- Respuesta estructurada: ``client.beta.messages.create`` con
  ``output_config.format`` (esquema JSON del modelo Pydantic) y validación
  propia. No se usa ``messages.parse()`` porque valida dentro de la llamada:
  un rechazo llegaría como ``ValidationError`` sin ``stop_reason``.
- Opus 5.5 razona siempre: no se envía ``thinking``. Tampoco ``temperature``,
  ``top_p``, ``top_k`` (rechazados en la API 2026-10-21) ni *prefill*.
"""

from __future__ import annotations

import time
from collections.abc import Iterator

import anthropic
import httpx2
import pydantic
from anthropic.types.anthropic_beta_param import AnthropicBetaParam
from anthropic.types.beta import (
    BetaFallbacksParam,
    BetaMessageParam,
    BetaOutputConfigParam,
    BetaRefusalStopDetails,
)

from utils.ai.base import (
    AIConfigError,
    AIError,
    AIInvalidOutputError,
    AIRateLimitError,
    AIRefusalError,
    AIRequestError,
    AIResult,
    AITruncatedError,
    AIUnavailableError,
    ResultSink,
    StructuredRequest,
    StructuredResult,
    T,
    TextRequest,
    TextStream,
)
from utils.ai.call_log import log_ai_call
from utils.ai.config import AISettings

FALLBACK_BETA: AnthropicBetaParam = 'server-side-fallback-2026-07-01'
TRUNCATION_STOP_REASONS = ('max_tokens', 'model_context_window_exceeded')


class AnthropicProvider:
    """Implementación de ``AIProvider`` con Claude."""

    name = 'anthropic'

    def __init__(self, settings: AISettings, *, http_client: httpx2.Client | None = None) -> None:
        """``http_client`` solo para tests (``httpx2.MockTransport``)."""
        self._settings = settings
        self.model = settings.model
        self._client = anthropic.Anthropic(
            api_key=settings.api_key,
            timeout=settings.timeout,
            max_retries=settings.max_retries,
            http_client=http_client,
        )
        self._betas: list[AnthropicBetaParam] | anthropic.Omit = (
            [FALLBACK_BETA] if settings.fallbacks else anthropic.omit
        )
        self._fallbacks: BetaFallbacksParam | anthropic.Omit = (
            'default' if settings.fallbacks else anthropic.omit
        )

    # ── Texto largo en streaming ─────────────────────────────────────────────

    def stream_text(self, request: TextRequest) -> TextStream:
        sink = ResultSink()
        return TextStream(self._stream(request, sink), sink)

    def _stream(self, request: TextRequest, sink: ResultSink) -> Iterator[str]:
        start = time.monotonic()
        outcome = 'ok'
        stop_reason: str | None = None
        input_tokens: int | None = None
        output_tokens: int | None = None
        request_id: str | None = None
        try:
            try:
                with self._client.beta.messages.stream(
                    model=self.model,
                    max_tokens=request.max_tokens or self._settings.max_tokens_text,
                    system=request.system,
                    messages=_user_message(request.prompt),
                    output_config=self._output_config(),
                    betas=self._betas,
                    fallbacks=self._fallbacks,
                ) as stream:
                    request_id = stream.request_id
                    yield from stream.text_stream
                    message = stream.get_final_message()
            except anthropic.AnthropicError as exc:
                request_id = request_id or _error_request_id(exc)
                raise _translate(exc) from exc
            stop_reason = message.stop_reason
            input_tokens = message.usage.input_tokens
            output_tokens = message.usage.output_tokens
            _check_stop(stop_reason, message.stop_details)
            sink.result = AIResult(
                provider=self.name,
                model=message.model,
                stop_reason=stop_reason or 'end_turn',
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                provider_request_id=request_id,
                duration_ms=_elapsed_ms(start),
            )
        except AIError as exc:
            outcome = exc.code
            raise
        except GeneratorExit:
            outcome = 'cancelled'
            raise
        finally:
            self._log('text', outcome, stop_reason, input_tokens, output_tokens,
                      start, request_id)

    # ── Respuesta estructurada ───────────────────────────────────────────────

    def generate_structured(self, request: StructuredRequest[T]) -> StructuredResult[T]:
        start = time.monotonic()
        outcome = 'ok'
        stop_reason: str | None = None
        input_tokens: int | None = None
        output_tokens: int | None = None
        request_id: str | None = None
        try:
            try:
                message = self._client.beta.messages.create(
                    model=self.model,
                    max_tokens=request.max_tokens or self._settings.max_tokens_structured,
                    system=request.system,
                    messages=_user_message(request.prompt),
                    output_config=self._output_config(
                        anthropic.transform_schema(request.output_model)
                    ),
                    betas=self._betas,
                    fallbacks=self._fallbacks,
                )
            except anthropic.AnthropicError as exc:
                request_id = _error_request_id(exc)
                raise _translate(exc) from exc
            request_id = _response_request_id(message)
            stop_reason = message.stop_reason
            input_tokens = message.usage.input_tokens
            output_tokens = message.usage.output_tokens
            # stop_reason antes que el contenido: un rechazo no es JSON válido
            _check_stop(stop_reason, message.stop_details)
            text = ''.join(block.text for block in message.content if block.type == 'text')
            try:
                value = request.output_model.model_validate_json(text)
            except pydantic.ValidationError as exc:
                raise AIInvalidOutputError() from exc
            return StructuredResult(
                value=value,
                result=AIResult(
                    provider=self.name,
                    model=message.model,
                    stop_reason=stop_reason or 'end_turn',
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    provider_request_id=request_id,
                    duration_ms=_elapsed_ms(start),
                ),
            )
        except AIError as exc:
            outcome = exc.code
            raise
        finally:
            self._log('structured', outcome, stop_reason, input_tokens, output_tokens,
                      start, request_id)

    # ── Internos ─────────────────────────────────────────────────────────────

    def _output_config(self, schema: dict[str, object] | None = None) -> BetaOutputConfigParam:
        config: BetaOutputConfigParam = {'effort': self._settings.effort}
        if schema is not None:
            config['format'] = {'type': 'json_schema', 'schema': schema}
        return config

    def _log(
        self,
        operation: str,
        outcome: str,
        stop_reason: str | None,
        input_tokens: int | None,
        output_tokens: int | None,
        start: float,
        request_id: str | None,
    ) -> None:
        log_ai_call(
            operation=operation,
            provider=self.name,
            model=self.model,
            effort=self._settings.effort,
            outcome=outcome,
            stop_reason=stop_reason,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            duration_ms=_elapsed_ms(start),
            provider_request_id=request_id,
        )


def _user_message(prompt: str) -> list[BetaMessageParam]:
    return [{'role': 'user', 'content': prompt}]


def _elapsed_ms(start: float) -> int:
    return int((time.monotonic() - start) * 1000)


def _check_stop(stop_reason: str | None, details: object | None) -> None:
    """Lanza el error propio si el modelo rechazó o la respuesta quedó cortada.

    ``details`` es ``message.stop_details``: desde anthropic 2.25 puede ser de varios tipos
    (uno por motivo de parada); solo el de rechazo trae categoría.
    """
    if stop_reason == 'refusal':
        category = details.category if isinstance(details, BetaRefusalStopDetails) else None
        raise AIRefusalError(str(category) if category is not None else None)
    if stop_reason in TRUNCATION_STOP_REASONS:
        raise AITruncatedError()


def _response_request_id(message: object) -> str | None:
    # ``_request_id`` es público pese al guion bajo (docs del SDK).
    value = getattr(message, '_request_id', None)
    return value if isinstance(value, str) else None


def _error_request_id(exc: anthropic.AnthropicError) -> str | None:
    if isinstance(exc, anthropic.APIStatusError):
        return exc.request_id
    return None


def _translate(exc: anthropic.AnthropicError) -> AIError:
    """Errores del SDK → errores propios, de más específico a más general."""
    if isinstance(exc, (anthropic.AuthenticationError, anthropic.PermissionDeniedError,
                        anthropic.NotFoundError)):
        return AIConfigError()
    if isinstance(exc, anthropic.RateLimitError):
        return AIRateLimitError()
    if isinstance(exc, anthropic.BadRequestError):
        return AIRequestError()
    if isinstance(exc, anthropic.APITimeoutError):  # subclase de APIConnectionError
        return AIUnavailableError('La IA tardó demasiado en responder. Inténtalo de nuevo.')
    if isinstance(exc, anthropic.APIConnectionError):
        return AIUnavailableError()
    if isinstance(exc, anthropic.APIStatusError):
        return AIUnavailableError() if exc.status_code >= 500 else AIRequestError()
    return AIUnavailableError()
