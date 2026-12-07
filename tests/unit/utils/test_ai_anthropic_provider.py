"""Tests de AnthropicProvider con httpx2.MockTransport: sin red y sin coste (AI-02, AI-05)."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import replace
from typing import Any

import anthropic
import httpx2
import pytest
from pydantic import BaseModel
from structlog.testing import capture_logs

from utils.ai import (
    AIConfigError,
    AIError,
    AIInvalidOutputError,
    AIRateLimitError,
    AIRefusalError,
    AIRequestError,
    AITruncatedError,
    AIUnavailableError,
    StructuredRequest,
    TextRequest,
)
from utils.ai.anthropic_provider import AnthropicProvider
from utils.ai.config import load_ai_settings

API_KEY = 'sk-ant-test-key-que-no-debe-salir'
PROMPT = 'Tema privado del borrador que no debe aparecer en el log'
SYSTEM = 'Eres un editor de blog.'

Handler = Callable[[httpx2.Request], httpx2.Response]


class Meta(BaseModel):
    title: str
    tags: list[str]


class Recorder:
    """Transporte simulado que guarda cada petición enviada."""

    def __init__(self, handler: Handler) -> None:
        self.handler = handler
        self.requests: list[httpx2.Request] = []

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        self.requests.append(request)
        return self.handler(request)

    def body(self, index: int = -1) -> dict[str, Any]:
        return json.loads(self.requests[index].content)


def _provider(handler: Handler, **config: Any) -> tuple[AnthropicProvider, Recorder]:
    settings = load_ai_settings(
        {'AI_PROVIDER': 'anthropic', 'ANTHROPIC_API_KEY': API_KEY, **config},
        allow_fake=False,
    )
    settings = replace(settings, max_retries=0)  # los errores no se reintentan en tests
    recorder = Recorder(handler)
    client = anthropic.DefaultHttpxClient(transport=httpx2.MockTransport(recorder))
    return AnthropicProvider(settings, http_client=client), recorder


def _message(content: list[dict[str, Any]], stop_reason: str | None, **extra: Any) -> dict[str, Any]:
    return {
        'id': 'msg_1', 'type': 'message', 'role': 'assistant', 'model': 'claude-opus-5-5',
        'content': content, 'stop_reason': stop_reason, 'stop_sequence': None,
        'usage': {'input_tokens': 12, 'output_tokens': 0}, **extra,
    }


def _sse(chunks: list[str], stop_reason: str, stop_details: dict[str, Any] | None = None) -> Handler:
    events: list[dict[str, Any]] = [
        {'type': 'message_start', 'message': _message([], None)},
        {'type': 'content_block_start', 'index': 0, 'content_block': {'type': 'text', 'text': ''}},
        *({'type': 'content_block_delta', 'index': 0,
           'delta': {'type': 'text_delta', 'text': chunk}} for chunk in chunks),
        {'type': 'content_block_stop', 'index': 0},
        {'type': 'message_delta',
         'delta': {'stop_reason': stop_reason, 'stop_sequence': None,
                   **({'stop_details': stop_details} if stop_details else {})},
         'usage': {'output_tokens': 7}},
        {'type': 'message_stop'},
    ]
    payload = ''.join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events)

    def handler(_: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(
            200, text=payload,
            headers={'content-type': 'text/event-stream', 'request-id': 'req_stream'},
        )

    return handler


def _json(text: str, stop_reason: str, **extra: Any) -> Handler:
    body = _message([{'type': 'text', 'text': text}], stop_reason, **extra)
    body['usage'] = {'input_tokens': 5, 'output_tokens': 9}

    def handler(_: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(200, json=body, headers={'request-id': 'req_json'})

    return handler


def _status(code: int, error_type: str) -> Handler:
    def handler(_: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(
            code, json={'type': 'error', 'error': {'type': error_type, 'message': 'x'}},
            headers={'request-id': 'req_error'},
        )

    return handler


def _raises(exc: Exception) -> Handler:
    def handler(_: httpx2.Request) -> httpx2.Response:
        raise exc

    return handler


def _text() -> TextRequest:
    return TextRequest(system=SYSTEM, prompt=PROMPT, operation_name='draft')


def _meta() -> StructuredRequest[Meta]:
    return StructuredRequest(system=SYSTEM, prompt=PROMPT, operation_name='meta', output_model=Meta)


REFUSAL_DETAILS = {'type': 'refusal', 'category': 'cyber', 'explanation': 'no'}


# ── Streaming ────────────────────────────────────────────────────────────────

def test_stream_yields_chunks_and_result() -> None:
    provider, _ = _provider(_sse(['Hola ', 'mundo'], 'end_turn'))
    stream = provider.stream_text(_text())
    assert list(stream) == ['Hola ', 'mundo']
    result = stream.result
    assert result.provider == 'anthropic'
    assert result.model == 'claude-opus-5-5'
    assert result.stop_reason == 'end_turn'
    assert (result.input_tokens, result.output_tokens) == (12, 7)
    assert result.provider_request_id == 'req_stream'


def test_request_body_and_headers() -> None:
    provider, recorder = _provider(_sse(['x'], 'end_turn'), AI_EFFORT='high')
    list(provider.stream_text(_text()))
    body = recorder.body()
    assert body['model'] == 'claude-opus-5-5'
    assert body['max_tokens'] == 64000
    assert body['stream'] is True
    assert body['output_config'] == {'effort': 'high'}
    assert body['fallbacks'] == 'default'
    assert body['system'] == SYSTEM
    assert body['messages'] == [{'role': 'user', 'content': PROMPT}]
    for forbidden in ('thinking', 'temperature', 'top_p', 'top_k'):
        assert forbidden not in body
    headers = recorder.requests[-1].headers
    assert 'server-side-fallback-2026-07-01' in headers['anthropic-beta']
    assert headers['anthropic-version'] == '2026-10-21'


def test_fallbacks_can_be_disabled() -> None:
    provider, recorder = _provider(_sse(['x'], 'end_turn'), AI_FALLBACKS='false')
    list(provider.stream_text(_text()))
    assert 'fallbacks' not in recorder.body()
    assert 'anthropic-beta' not in recorder.requests[-1].headers


def test_request_max_tokens_overrides_default() -> None:
    provider, recorder = _provider(_sse(['x'], 'end_turn'))
    list(provider.stream_text(TextRequest(SYSTEM, PROMPT, 'draft', max_tokens=1000)))
    assert recorder.body()['max_tokens'] == 1000


def test_stream_refusal_after_partial_text() -> None:
    provider, _ = _provider(_sse(['parcial'], 'refusal', REFUSAL_DETAILS))
    received: list[str] = []
    with pytest.raises(AIRefusalError) as excinfo:
        received.extend(provider.stream_text(_text()))
    assert received == ['parcial']
    assert excinfo.value.category == 'cyber'


@pytest.mark.parametrize('stop_reason', ['max_tokens', 'model_context_window_exceeded'])
def test_stream_truncated(stop_reason: str) -> None:
    provider, _ = _provider(_sse(['corto'], stop_reason))
    with pytest.raises(AITruncatedError):
        list(provider.stream_text(_text()))


# ── Salida estructurada ──────────────────────────────────────────────────────

def test_structured_ok_and_schema_sent() -> None:
    provider, recorder = _provider(_json('{"title": "Título", "tags": ["flask"]}', 'end_turn'))
    result = provider.generate_structured(_meta())
    assert result.value == Meta(title='Título', tags=['flask'])
    assert result.result.provider_request_id == 'req_json'
    assert (result.result.input_tokens, result.result.output_tokens) == (5, 9)
    body = recorder.body()
    assert body['max_tokens'] == 16000
    assert 'stream' not in body
    assert body['output_config']['effort'] == 'medium'
    fmt = body['output_config']['format']
    assert fmt['type'] == 'json_schema'
    assert fmt['schema']['additionalProperties'] is False
    assert set(fmt['schema']['required']) == {'title', 'tags'}
    assert body['fallbacks'] == 'default'


def test_structured_refusal_checked_before_parsing() -> None:
    provider, _ = _provider(_json('Lo siento, no puedo.', 'refusal', stop_details=REFUSAL_DETAILS))
    with pytest.raises(AIRefusalError) as excinfo:
        provider.generate_structured(_meta())
    assert excinfo.value.category == 'cyber'


def test_structured_truncated() -> None:
    provider, _ = _provider(_json('{"title": "ab', 'max_tokens'))
    with pytest.raises(AITruncatedError):
        provider.generate_structured(_meta())


@pytest.mark.parametrize('text', ['no es json', '{"titulo": 1}', '{"title": "x"}'])
def test_structured_invalid_output(text: str) -> None:
    provider, _ = _provider(_json(text, 'end_turn'))
    with pytest.raises(AIInvalidOutputError):
        provider.generate_structured(_meta())


# ── Traducción de errores ────────────────────────────────────────────────────

@pytest.mark.parametrize(('handler', 'expected'), [
    (_status(401, 'authentication_error'), AIConfigError),
    (_status(403, 'permission_error'), AIConfigError),
    (_status(404, 'not_found_error'), AIConfigError),
    (_status(429, 'rate_limit_error'), AIRateLimitError),
    (_status(400, 'invalid_request_error'), AIRequestError),
    (_status(413, 'request_too_large'), AIRequestError),
    (_status(500, 'api_error'), AIUnavailableError),
    (_status(529, 'overloaded_error'), AIUnavailableError),
    (_raises(httpx2.ConnectError('sin red')), AIUnavailableError),
    (_raises(httpx2.ReadTimeout('lento')), AIUnavailableError),
])
def test_sdk_errors_translated(handler: Handler, expected: type[AIError]) -> None:
    provider, _ = _provider(handler)
    with pytest.raises(expected) as excinfo:
        provider.generate_structured(_meta())
    assert isinstance(excinfo.value.__cause__, anthropic.AnthropicError)
    with pytest.raises(expected):
        list(provider.stream_text(_text()))


def test_error_messages_do_not_leak_key_or_prompt() -> None:
    provider, _ = _provider(_status(401, 'authentication_error'))
    with pytest.raises(AIConfigError) as excinfo:
        provider.generate_structured(_meta())
    assert API_KEY not in excinfo.value.user_message
    assert PROMPT not in excinfo.value.user_message


# ── Registro (AI-05) ─────────────────────────────────────────────────────────

def _ai_calls(logs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [entry for entry in logs if entry.get('event') == 'ai.call']


def test_log_ok_calls_without_content_or_key() -> None:
    provider, _ = _provider(_sse(['texto generado privado'], 'end_turn'))
    json_provider, _ = _provider(_json('{"title": "Título privado", "tags": []}', 'end_turn'))
    with capture_logs() as logs:
        list(provider.stream_text(_text()))
        json_provider.generate_structured(_meta())
    calls = _ai_calls(logs)
    assert [c['operation'] for c in calls] == ['text', 'structured']
    stream_call, json_call = calls
    assert stream_call['outcome'] == 'ok'
    assert stream_call['provider'] == 'anthropic'
    assert stream_call['model'] == 'claude-opus-5-5'
    assert stream_call['effort'] == 'medium'
    assert stream_call['stop_reason'] == 'end_turn'
    assert (stream_call['input_tokens'], stream_call['output_tokens']) == (12, 7)
    assert stream_call['provider_request_id'] == 'req_stream'
    assert isinstance(stream_call['duration_ms'], int)
    assert 'request_id' in stream_call
    assert json_call['provider_request_id'] == 'req_json'
    dumped = repr(logs)
    for secret in (API_KEY, PROMPT, SYSTEM, 'texto generado privado', 'Título privado'):
        assert secret not in dumped


def test_log_error_outcome_with_provider_request_id() -> None:
    provider, _ = _provider(_status(429, 'rate_limit_error'))
    with capture_logs() as logs:
        with pytest.raises(AIRateLimitError):
            provider.generate_structured(_meta())
    (call,) = _ai_calls(logs)
    assert call['outcome'] == 'rate_limit'
    assert call['provider_request_id'] == 'req_error'


def test_log_refusal_keeps_tokens() -> None:
    provider, _ = _provider(_sse(['x'], 'refusal', REFUSAL_DETAILS))
    with capture_logs() as logs:
        with pytest.raises(AIRefusalError):
            list(provider.stream_text(_text()))
    (call,) = _ai_calls(logs)
    assert call['outcome'] == 'refusal'
    assert call['stop_reason'] == 'refusal'
    assert call['output_tokens'] == 7


def test_abandoned_stream_logs_cancelled() -> None:
    provider, _ = _provider(_sse(['a', 'b', 'c'], 'end_turn'))
    with capture_logs() as logs:
        iterator = iter(provider.stream_text(_text()))
        assert next(iterator) == 'a'
        iterator.close()
    (call,) = _ai_calls(logs)
    assert call['outcome'] == 'cancelled'
