"""Tests del contrato de IA: TextStream y jerarquía de errores (AI-01)."""

from __future__ import annotations

from collections.abc import Iterator

import pytest

from utils.ai import (
    AIConfigError,
    AIDisabledError,
    AIError,
    AIInvalidOutputError,
    AIRateLimitError,
    AIRefusalError,
    AIRequestError,
    AIResult,
    AITruncatedError,
    AIUnavailableError,
    TextStream,
)
from utils.ai.base import ResultSink

RESULT = AIResult(
    provider='p', model='m', stop_reason='end_turn', input_tokens=1,
    output_tokens=2, provider_request_id='req', duration_ms=3,
)


def _stream(chunks: list[str], *, fail: AIError | None = None) -> tuple[TextStream, list[str]]:
    events: list[str] = []
    sink = ResultSink()

    def gen() -> Iterator[str]:
        try:
            yield from chunks
            if fail is not None:
                raise fail
            sink.result = RESULT
        except GeneratorExit:
            events.append('cancelled')
            raise

    return TextStream(gen(), sink), events


def test_text_stream_yields_chunks_then_exposes_result() -> None:
    stream, _ = _stream(['Hola ', 'mundo'])
    assert list(stream) == ['Hola ', 'mundo']
    assert stream.result is RESULT


def test_text_stream_result_before_exhaustion_raises() -> None:
    stream, _ = _stream(['a'])
    with pytest.raises(RuntimeError):
        _ = stream.result


def test_text_stream_error_surfaces_after_partial_text() -> None:
    stream, _ = _stream(['parcial'], fail=AIRefusalError('cyber'))
    received: list[str] = []
    with pytest.raises(AIRefusalError) as excinfo:
        for chunk in stream:
            received.append(chunk)
    assert received == ['parcial']
    assert excinfo.value.category == 'cyber'
    with pytest.raises(RuntimeError):
        _ = stream.result


def test_text_stream_abandoned_closes_provider_generator() -> None:
    stream, events = _stream(['a', 'b', 'c'])
    iterator = iter(stream)
    assert next(iterator) == 'a'
    iterator.close()  # p. ej. el navegador cierra la conexión
    assert events == ['cancelled']


@pytest.mark.parametrize('error_cls', [
    AIConfigError, AIRateLimitError, AIUnavailableError, AIRequestError,
    AITruncatedError, AIInvalidOutputError,
])
def test_errors_have_spanish_user_message_and_code(error_cls: type[AIError]) -> None:
    error = error_cls()
    assert isinstance(error, AIError)
    assert error.user_message
    assert error.code != AIError.code
    assert str(error) == error.user_message


def test_disabled_error_explains_reason() -> None:
    error = AIDisabledError('missing_key')
    assert error.reason == 'missing_key'
    assert 'ANTHROPIC_API_KEY' in error.user_message
    assert AIDisabledError('otra').user_message == 'La IA no está disponible.'


def test_custom_user_message_overrides_default() -> None:
    assert AIUnavailableError('Mensaje propio').user_message == 'Mensaje propio'
