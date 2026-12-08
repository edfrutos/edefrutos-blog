"""Asistente del editor: validación, prompts, limpieza y metadatos (GEN-02, GEN-03)."""

from __future__ import annotations

import pytest

from utils.ai import AIInvalidOutputError
from utils.ai.assist import (
    ASSIST_TEXT_MAX,
    METADATA_PROMPT_CHARS,
    TAGS_MAX,
    AssistOptions,
    MetadataInput,
    PostMetadata,
    build_assist_request,
    build_metadata_request,
    clean_assist_output,
    normalize_metadata,
    parse_assist_form,
    parse_metadata_form,
)
from utils.seo_helpers import META_DESCRIPTION_MAX

# ── parse_assist_form ────────────────────────────────────────────────────────

@pytest.mark.parametrize('action', ['rewrite', 'summarize', 'correct'])
def test_parse_assist_form_accepts_valid_actions(action: str) -> None:
    result = parse_assist_form({'action': action, 'text': '  Hola mundo.\n'})
    assert result == AssistOptions(action=action, text='  Hola mundo.\n')  # type: ignore[arg-type]


def test_parse_assist_form_rejects_unknown_action_and_empty_text() -> None:
    result = parse_assist_form({'action': 'translate', 'text': '   '})
    assert result == ['La acción elegida no es válida.', 'No hay texto sobre el que trabajar.']


def test_parse_assist_form_rejects_too_long_text() -> None:
    result = parse_assist_form({'action': 'rewrite', 'text': 'a' * (ASSIST_TEXT_MAX + 1)})
    assert isinstance(result, list)
    assert '20.000 caracteres' in result[0]


def test_parse_assist_form_accepts_limit() -> None:
    assert isinstance(parse_assist_form({'action': 'correct', 'text': 'a' * ASSIST_TEXT_MAX}), AssistOptions)


# ── build_assist_request ─────────────────────────────────────────────────────

@pytest.mark.parametrize(('action', 'keyword'), [
    ('rewrite', 'Reescribe'),
    ('summarize', 'Resume'),
    ('correct', 'Corrige solo'),
])
def test_build_assist_request_per_action(action: str, keyword: str) -> None:
    request = build_assist_request(AssistOptions(action=action, text='Texto *original*.'))  # type: ignore[arg-type]
    assert request.operation_name == f'assist_{action}'
    assert keyword in request.prompt
    assert '<texto>\nTexto *original*.\n</texto>' in request.prompt
    assert 'sin envolver la respuesta en un bloque de código' in request.system
    assert 'español de España' in request.system


# ── clean_assist_output ──────────────────────────────────────────────────────

def test_clean_assist_output_strips_whitespace() -> None:
    assert clean_assist_output('\n  Texto final.  \n') == 'Texto final.'


@pytest.mark.parametrize('fence', ['```', '```markdown', '```md'])
def test_clean_assist_output_removes_wrapping_fence(fence: str) -> None:
    assert clean_assist_output(f'{fence}\n# Título\n\nCuerpo.\n```') == '# Título\n\nCuerpo.'


def test_clean_assist_output_keeps_inner_code_blocks() -> None:
    text = 'Antes.\n\n```python\nprint(1)\n```\n\nDespués.'
    assert clean_assist_output(text) == text


def test_clean_assist_output_keeps_text_that_is_several_code_blocks() -> None:
    text = '```python\nprint(1)\n```\n\nTexto\n\n```bash\nls\n```'
    assert clean_assist_output(text) == text


@pytest.mark.parametrize('text', ['', '   ', '```\n\n```'])
def test_clean_assist_output_empty_raises(text: str) -> None:
    with pytest.raises(AIInvalidOutputError):
        clean_assist_output(text)


# ── parse_metadata_form / build_metadata_request ─────────────────────────────

def test_parse_metadata_form_requires_content() -> None:
    assert parse_metadata_form({'title': 'T', 'content': '  '}) == [
        'Escribe el contenido antes de pedir metadatos.'
    ]


def test_parse_metadata_form_title_limit() -> None:
    result = parse_metadata_form({'title': 'x' * 201, 'content': 'Algo'})
    assert result == ['El título no puede superar 200 caracteres.']


def test_build_metadata_request_truncates_content_and_includes_title() -> None:
    content = 'a' * (METADATA_PROMPT_CHARS + 500)
    request = build_metadata_request(MetadataInput(title='Mi título', content=content))
    assert request.output_model is PostMetadata
    assert request.operation_name == 'metadata'
    assert 'Título actual:\nMi título' in request.prompt
    assert 'a' * METADATA_PROMPT_CHARS + '\n</articulo>' in request.prompt
    assert 'a' * (METADATA_PROMPT_CHARS + 1) not in request.prompt


def test_build_metadata_request_without_title() -> None:
    request = build_metadata_request(MetadataInput(title='', content='Cuerpo'))
    assert 'Título actual' not in request.prompt


# ── normalize_metadata ───────────────────────────────────────────────────────

def test_normalize_metadata_applies_blog_rules() -> None:
    long_meta = ' '.join(['palabra'] * 40)
    suggestion = normalize_metadata(PostMetadata(
        title='  «Gunicorn   con hilos»  ',
        meta_description=f'"{long_meta}"',
        tags=['Python', ' python ', 'Flask, Gunicorn', '#Docker', '', 'a' * 60, 'x', 'y', 'z'],
    ))
    assert suggestion.title == 'Gunicorn con hilos'
    assert len(suggestion.meta_description) <= META_DESCRIPTION_MAX
    assert suggestion.meta_description.endswith('…')
    assert suggestion.tags == ['python', 'flask gunicorn', 'docker', 'a' * 40, 'x', 'y']
    assert len(suggestion.tags) == TAGS_MAX
    assert suggestion.tags_csv == 'python, flask gunicorn, docker, ' + 'a' * 40 + ', x, y'


def test_normalize_metadata_empty_title_keeps_current() -> None:
    suggestion = normalize_metadata(
        PostMetadata(title='  ', meta_description='Resumen corto.', tags=['flask']),
        current_title='Título actual',
    )
    assert suggestion.title == 'Título actual'


def test_normalize_metadata_all_empty_raises() -> None:
    with pytest.raises(AIInvalidOutputError):
        normalize_metadata(PostMetadata(title='', meta_description=' ', tags=[' , ']))
