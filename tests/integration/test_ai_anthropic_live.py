"""Humo opcional contra la API real de Anthropic (gasta tokens).

Solo se ejecuta con ``pytest -m anthropic_live`` y ``ANTHROPIC_API_KEY`` en el
entorno; no forma parte de ningún workflow de CI.
"""

from __future__ import annotations

import os

import pytest
from pydantic import BaseModel

from utils.ai import StructuredRequest, TextRequest
from utils.ai.anthropic_provider import AnthropicProvider
from utils.ai.config import load_ai_settings

pytestmark = [
    pytest.mark.anthropic_live,
    pytest.mark.skipif(
        not os.environ.get('ANTHROPIC_API_KEY'),
        reason='Requiere ANTHROPIC_API_KEY',
    ),
]


class Tags(BaseModel):
    tags: list[str]


@pytest.fixture(scope='module')
def provider() -> AnthropicProvider:
    settings = load_ai_settings(
        {
            'AI_PROVIDER': 'anthropic',
            'ANTHROPIC_API_KEY': os.environ.get('ANTHROPIC_API_KEY'),
            'AI_MODEL': os.environ.get('AI_MODEL', 'claude-opus-5-5'),
            'AI_EFFORT': 'low',
        },
        allow_fake=False,
    )
    assert settings.disabled_reason is None
    return AnthropicProvider(settings)


def test_live_stream_text(provider: AnthropicProvider) -> None:
    stream = provider.stream_text(TextRequest(
        system='Responde en español, en una sola frase.',
        prompt='Di hola al lector de un blog sobre Flask.',
        operation_name='smoke_text',
        max_tokens=2000,
    ))
    text = ''.join(stream)
    assert text.strip()
    assert stream.result.output_tokens > 0
    assert stream.result.provider_request_id


def test_live_structured(provider: AnthropicProvider) -> None:
    result = provider.generate_structured(StructuredRequest(
        system='Propón etiquetas cortas en minúsculas.',
        prompt='Entrada: cómo desplegar Flask con Gunicorn y Docker. Devuelve 3 etiquetas.',
        operation_name='smoke_structured',
        output_model=Tags,
        max_tokens=2000,
    ))
    assert 1 <= len(result.value.tags) <= 5
