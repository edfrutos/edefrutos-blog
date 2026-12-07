"""Tests de FakeProvider y del registro ai.call (AI-04, AI-05)."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import BaseModel
from structlog.testing import capture_logs

from utils.ai import (
    AIInvalidOutputError,
    AIRateLimitError,
    AIRefusalError,
    AITruncatedError,
    StructuredRequest,
    TextRequest,
)
from utils.ai.fake import FakeProvider

PROMPT = 'Escribe sobre el contenido privado del borrador'


class Meta(BaseModel):
    title: str
    tags: list[str]


class Other(BaseModel):
    value: int


def _text(operation: str = 'draft') -> TextRequest:
    return TextRequest(system='Eres un editor.', prompt=PROMPT, operation_name=operation)


def _structured(model: type[BaseModel] = Meta) -> StructuredRequest[Any]:
    return StructuredRequest(system='s', prompt=PROMPT, operation_name='meta', output_model=model)


def _ai_calls(logs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [entry for entry in logs if entry.get('event') == 'ai.call']


def test_default_text_is_deterministic() -> None:
    provider = FakeProvider()
    first = list(provider.stream_text(_text('draft')))
    second = list(provider.stream_text(_text('draft')))
    assert first == second == ['[fake] ', 'draft']
    assert len(provider.calls) == 2


def test_queued_texts_in_order_and_result() -> None:
    provider = FakeProvider()
    provider.queue_text(['uno ', 'dos'])
    provider.queue_text(['tres'])
    stream = provider.stream_text(_text())
    assert ''.join(stream) == 'uno dos'
    assert stream.result.stop_reason == 'end_turn'
    assert stream.result.provider == 'fake'
    assert ''.join(provider.stream_text(_text())) == 'tres'


def test_refusal_and_truncation_raise_at_end_of_stream() -> None:
    provider = FakeProvider()
    provider.queue_text(['parcial'], stop_reason='refusal', refusal_category='bio')
    provider.queue_text(['corto'], stop_reason='max_tokens')

    received: list[str] = []
    with pytest.raises(AIRefusalError) as excinfo:
        received.extend(provider.stream_text(_text()))
    assert excinfo.value.category == 'bio'
    assert received == ['parcial']

    with pytest.raises(AITruncatedError):
        list(provider.stream_text(_text()))


def test_queued_error_raises_on_next_call() -> None:
    provider = FakeProvider()
    provider.queue_error(AIRateLimitError())
    stream = provider.stream_text(_text())  # como el real: falla al iterar
    with pytest.raises(AIRateLimitError):
        list(stream)
    provider.queue_error(AIRateLimitError())
    with pytest.raises(AIRateLimitError):
        provider.generate_structured(_structured())


def test_structured_returns_queued_value() -> None:
    provider = FakeProvider()
    provider.queue_structured(Meta(title='Título', tags=['flask']))
    result = provider.generate_structured(_structured())
    assert result.value == Meta(title='Título', tags=['flask'])
    assert result.result.stop_reason == 'end_turn'


def test_structured_without_queue_or_wrong_type_is_invalid_output() -> None:
    provider = FakeProvider()
    with pytest.raises(AIInvalidOutputError):
        provider.generate_structured(_structured())
    provider.queue_structured(Other(value=1))
    with pytest.raises(AIInvalidOutputError):
        provider.generate_structured(_structured(Meta))


def test_logs_one_ai_call_per_call_without_content() -> None:
    provider = FakeProvider(model='fake-x')
    provider.queue_text(['texto generado secreto'])
    provider.queue_structured(Meta(title='Título secreto', tags=[]))
    with capture_logs() as logs:
        list(provider.stream_text(_text('draft')))
        provider.generate_structured(_structured())
    calls = _ai_calls(logs)
    assert [c['operation'] for c in calls] == ['text', 'structured']
    for call in calls:
        assert call['outcome'] == 'ok'
        assert call['model'] == 'fake-x'
        assert call['provider'] == 'fake'
        for key in ('effort', 'stop_reason', 'input_tokens', 'output_tokens',
                    'duration_ms', 'provider_request_id', 'request_id'):
            assert key in call
    dumped = repr(logs)
    assert PROMPT not in dumped
    assert 'texto generado secreto' not in dumped
    assert 'Título secreto' not in dumped


def test_logs_error_outcome_and_cancelled() -> None:
    provider = FakeProvider()
    provider.queue_text(['x'], stop_reason='refusal')
    provider.queue_text(['a', 'b', 'c'])
    with capture_logs() as logs:
        with pytest.raises(AIRefusalError):
            list(provider.stream_text(_text()))
        iterator = iter(provider.stream_text(_text()))
        next(iterator)
        iterator.close()
    assert [c['outcome'] for c in _ai_calls(logs)] == ['refusal', 'cancelled']
