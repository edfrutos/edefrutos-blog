"""Proveedor de IA determinista para tests: nunca usa la red ni gasta dinero."""

from __future__ import annotations

from collections import deque
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel

from utils.ai.base import (
    AIError,
    AIInvalidOutputError,
    AIRefusalError,
    AIResult,
    AITruncatedError,
    ResultSink,
    StructuredRequest,
    StructuredResult,
    T,
    TextRequest,
    TextStream,
)
from utils.ai.call_log import log_ai_call


@dataclass(frozen=True)
class _QueuedText:
    chunks: list[str]
    stop_reason: str
    refusal_category: str | None


class FakeProvider:
    """Respuestas programables, registro de llamadas y errores inyectables.

    Sin respuesta encolada, ``stream_text`` devuelve ``['[fake] ', operation_name]``
    y ``generate_structured`` lanza ``AIInvalidOutputError`` (no inventa campos).
    Los errores encolados con ``queue_error`` se lanzan en la siguiente llamada
    (durante la iteración, en el caso del stream, igual que el proveedor real).
    """

    name = 'fake'

    def __init__(self, model: str = 'fake-model', effort: str = 'medium') -> None:
        self.model = model
        self.effort = effort
        self.calls: list[TextRequest | StructuredRequest[Any]] = []
        self._texts: deque[_QueuedText] = deque()
        self._values: deque[BaseModel] = deque()
        self._errors: deque[AIError] = deque()

    # ── Programación ─────────────────────────────────────────────────────────

    def queue_text(
        self,
        chunks: list[str],
        stop_reason: str = 'end_turn',
        refusal_category: str | None = None,
    ) -> None:
        self._texts.append(_QueuedText(list(chunks), stop_reason, refusal_category))

    def queue_structured(self, value: BaseModel) -> None:
        self._values.append(value)

    def queue_error(self, error: AIError) -> None:
        self._errors.append(error)

    # ── AIProvider ───────────────────────────────────────────────────────────

    def stream_text(self, request: TextRequest) -> TextStream:
        self.calls.append(request)
        sink = ResultSink()
        error = self._errors.popleft() if self._errors else None
        queued = (
            self._texts.popleft()
            if self._texts
            else _QueuedText(['[fake] ', request.operation_name], 'end_turn', None)
        )
        return TextStream(self._generate(request, queued, error, sink), sink)

    def _generate(
        self,
        request: TextRequest,
        queued: _QueuedText,
        error: AIError | None,
        sink: ResultSink,
    ) -> Iterator[str]:
        outcome = 'ok'
        try:
            if error is not None:
                raise error
            yield from queued.chunks
            if queued.stop_reason == 'refusal':
                raise AIRefusalError(queued.refusal_category)
            if queued.stop_reason in ('max_tokens', 'model_context_window_exceeded'):
                raise AITruncatedError()
            sink.result = self._result(
                queued.stop_reason, len(request.prompt), len(''.join(queued.chunks))
            )
        except AIError as exc:
            outcome = exc.code
            raise
        except GeneratorExit:
            outcome = 'cancelled'
            raise
        finally:
            self._log(
                'text',
                outcome,
                queued.stop_reason if error is None else None,
                len(request.prompt),
                len(''.join(queued.chunks)),
            )

    def generate_structured(self, request: StructuredRequest[T]) -> StructuredResult[T]:
        self.calls.append(request)
        outcome = 'ok'
        try:
            if self._errors:
                raise self._errors.popleft()
            value = self._values.popleft() if self._values else None
            if not isinstance(value, request.output_model):
                raise AIInvalidOutputError()
            return StructuredResult(
                value=value,
                result=self._result('end_turn', len(request.prompt), 0),
            )
        except AIError as exc:
            outcome = exc.code
            raise
        finally:
            self._log('structured', outcome, 'end_turn' if outcome == 'ok' else None,
                      len(request.prompt), 0)

    # ── Internos ─────────────────────────────────────────────────────────────

    def _result(self, stop_reason: str, input_tokens: int, output_tokens: int) -> AIResult:
        return AIResult(
            provider=self.name,
            model=self.model,
            stop_reason=stop_reason,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            provider_request_id='fake-request',
            duration_ms=0,
        )

    def _log(
        self,
        operation: str,
        outcome: str,
        stop_reason: str | None,
        input_tokens: int,
        output_tokens: int,
    ) -> None:
        log_ai_call(
            operation=operation,
            provider=self.name,
            model=self.model,
            effort=self.effort,
            outcome=outcome,
            stop_reason=stop_reason,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            duration_ms=0,
            provider_request_id='fake-request',
        )
