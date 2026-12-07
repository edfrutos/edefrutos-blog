"""Tests de configuración AI_* y de la fábrica de proveedores (AI-03)."""

from __future__ import annotations

from typing import Any

import pytest
from flask import Flask

from utils.ai import (
    AIDisabledError,
    NullProvider,
    TextRequest,
    ai_status,
    get_ai_provider,
    get_ai_settings,
    init_ai,
)
from utils.ai.config import load_ai_settings
from utils.ai.fake import FakeProvider

SECRET = 'sk-ant-test-secret-que-no-debe-salir'


def _settings(allow_fake: bool = False, **config: Any):
    return load_ai_settings(config, allow_fake=allow_fake)


def test_defaults_without_key_are_disabled_missing_key() -> None:
    settings = _settings()
    assert settings.provider == 'anthropic'
    assert settings.model == 'claude-opus-5-5'
    assert settings.effort == 'medium'
    assert settings.timeout == 120.0
    assert settings.max_retries == 2
    assert settings.fallbacks is True
    assert settings.max_tokens_text == 64000
    assert settings.max_tokens_structured == 16000
    assert settings.disabled_reason == 'missing_key'


def test_anthropic_with_key_is_usable() -> None:
    settings = _settings(AI_PROVIDER='Anthropic', ANTHROPIC_API_KEY=SECRET, AI_EFFORT='HIGH')
    assert settings.disabled_reason is None
    assert settings.effort == 'high'


@pytest.mark.parametrize(('config', 'reason'), [
    ({'AI_PROVIDER': 'none', 'ANTHROPIC_API_KEY': SECRET}, 'disabled'),
    ({'AI_PROVIDER': 'openai', 'ANTHROPIC_API_KEY': SECRET}, 'unknown_provider'),
    ({'ANTHROPIC_API_KEY': SECRET, 'AI_EFFORT': 'altísimo'}, 'invalid_effort'),
    ({'AI_PROVIDER': 'fake'}, 'fake_not_allowed'),
    ({'ANTHROPIC_API_KEY': '   '}, 'missing_key'),
])
def test_invalid_or_disabled_configs_never_raise(config: dict[str, Any], reason: str) -> None:
    assert _settings(**config).disabled_reason == reason


def test_fake_allowed_in_explicit_dev_or_testing() -> None:
    assert _settings(allow_fake=True, AI_PROVIDER='fake').disabled_reason is None


def test_bad_numbers_fall_back_to_defaults() -> None:
    settings = _settings(
        AI_TIMEOUT='abc', AI_MAX_RETRIES='-3', AI_MAX_TOKENS_TEXT='0', AI_FALLBACKS='false',
    )
    assert settings.timeout == 120.0
    assert settings.max_retries == 2
    assert settings.max_tokens_text == 64000
    assert settings.fallbacks is False


def test_numbers_from_env_strings() -> None:
    settings = _settings(AI_TIMEOUT='30', AI_MAX_RETRIES='0', AI_MAX_TOKENS_STRUCTURED='2000')
    assert settings.timeout == 30.0
    assert settings.max_retries == 0
    assert settings.max_tokens_structured == 2000


def test_key_never_in_repr_or_status() -> None:
    settings = _settings(ANTHROPIC_API_KEY=SECRET)
    assert SECRET not in repr(settings)
    assert SECRET not in str(ai_status(settings))


def test_status_shape() -> None:
    assert ai_status(_settings(AI_PROVIDER='none')) == {
        'configured': False, 'provider': 'none', 'model': 'claude-opus-5-5', 'reason': 'disabled',
    }
    usable = ai_status(_settings(allow_fake=True, AI_PROVIDER='fake'))
    assert usable == {'configured': True, 'provider': 'fake', 'model': 'claude-opus-5-5'}


# ── Fábrica ──────────────────────────────────────────────────────────────────

def _app(**config: Any) -> Flask:
    app = Flask(__name__)
    app.config.update(config)
    return app


def test_init_ai_disabled_registers_null_provider() -> None:
    app = _app(AI_PROVIDER='none')
    init_ai(app, allow_fake=False)
    with app.app_context():
        provider = get_ai_provider()
        assert isinstance(provider, NullProvider)
        with pytest.raises(AIDisabledError) as excinfo:
            provider.stream_text(TextRequest('s', 'p', 'op'))
        assert excinfo.value.reason == 'disabled'


def test_init_ai_fake_registers_fake_provider() -> None:
    app = _app(AI_PROVIDER='fake', AI_MODEL='fake-1')
    init_ai(app, allow_fake=True)
    with app.app_context():
        provider = get_ai_provider()
        assert isinstance(provider, FakeProvider)
        assert provider.model == 'fake-1'


def test_init_ai_anthropic_with_key_registers_real_provider() -> None:
    from utils.ai.anthropic_provider import AnthropicProvider

    app = _app(AI_PROVIDER='anthropic', ANTHROPIC_API_KEY=SECRET)
    settings = init_ai(app, allow_fake=False)
    assert settings.disabled_reason is None
    with app.app_context():
        provider = get_ai_provider()
        assert isinstance(provider, AnthropicProvider)  # construirlo no llama a la red
        assert provider.model == 'claude-opus-5-5'


def test_get_ai_provider_without_init_is_disabled() -> None:
    with _app().app_context():
        assert isinstance(get_ai_provider(), NullProvider)
        assert get_ai_settings() is None


def test_create_app_testing_has_ai_disabled() -> None:
    from app import create_app

    app = create_app('testing')
    with app.app_context():
        settings = get_ai_settings()
        assert settings is not None
        assert settings.disabled_reason == 'disabled'


def test_missing_sdk_disables_ai_instead_of_crashing(monkeypatch: pytest.MonkeyPatch) -> None:
    import sys

    # Simula el paquete anthropic sin instalar (None en sys.modules → ImportError)
    monkeypatch.setitem(sys.modules, 'anthropic', None)
    monkeypatch.delitem(sys.modules, 'utils.ai.anthropic_provider', raising=False)
    app = _app(AI_PROVIDER='anthropic', ANTHROPIC_API_KEY=SECRET)
    settings = init_ai(app, allow_fake=False)
    assert settings.disabled_reason == 'sdk_missing'
    assert ai_status(settings)['configured'] is False
    with app.app_context():
        provider = get_ai_provider()
        assert isinstance(provider, NullProvider)
        with pytest.raises(AIDisabledError) as excinfo:
            provider.stream_text(TextRequest('s', 'p', 'op'))
        assert 'pip install' in excinfo.value.user_message
