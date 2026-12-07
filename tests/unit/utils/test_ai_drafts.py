"""Tests de utils/ai/drafts.py: formulario, prompt, título y SSE (GEN-01)."""

from __future__ import annotations

import json

import pytest

from utils.ai import AIInvalidOutputError
from utils.ai.drafts import (
    DRAFT_SYSTEM,
    DraftOptions,
    build_draft_request,
    parse_draft_form,
    split_draft,
    sse_event,
)


# ── Formulario ───────────────────────────────────────────────────────────────

def test_parse_minimal_form_uses_defaults() -> None:
    options = parse_draft_form({'topic': '  Flask y Docker  '})
    assert options == DraftOptions(topic='Flask y Docker', tone='neutro', length='media')


def test_parse_full_form() -> None:
    options = parse_draft_form({
        'topic': 'Gunicorn', 'tone': 'tecnico', 'length': 'larga',
        'audience': 'devops', 'instructions': 'Incluye ejemplos',
    })
    assert options == DraftOptions('Gunicorn', 'tecnico', 'larga', 'devops', 'Incluye ejemplos')


@pytest.mark.parametrize(('form', 'fragment'), [
    ({}, 'obligatorio'),
    ({'topic': '   '}, 'obligatorio'),
    ({'topic': 'x' * 301}, '300'),
    ({'topic': 'ok', 'audience': 'x' * 201}, '200'),
    ({'topic': 'ok', 'instructions': 'x' * 2001}, '2000'),
    ({'topic': 'ok', 'tone': 'agresivo'}, 'tono'),
    ({'topic': 'ok', 'length': 'infinita'}, 'extensión'),
])
def test_parse_invalid_form(form: dict[str, str], fragment: str) -> None:
    errors = parse_draft_form(form)
    assert isinstance(errors, list)
    assert any(fragment in error for error in errors)


def test_parse_reports_all_errors() -> None:
    errors = parse_draft_form({'tone': 'x', 'length': 'y'})
    assert isinstance(errors, list)
    assert len(errors) == 3


# ── Prompt ───────────────────────────────────────────────────────────────────

def test_build_request_contains_options() -> None:
    request = build_draft_request(
        DraftOptions('Despliegue con Gunicorn', 'cercano', 'corta', 'principiantes', 'Usa Docker')
    )
    assert request.system == DRAFT_SYSTEM
    assert request.operation_name == 'draft'
    for fragment in ('Despliegue con Gunicorn', 'cercano', '400 palabras', 'principiantes', 'Usa Docker'):
        assert fragment in request.prompt


def test_build_request_omits_empty_optional_blocks() -> None:
    request = build_draft_request(DraftOptions('Tema'))
    assert 'Público' not in request.prompt
    assert 'Instrucciones' not in request.prompt
    assert '800 palabras' in request.prompt


def test_system_prompt_asks_for_h1_title_and_no_preamble() -> None:
    assert '# Título' in DRAFT_SYSTEM
    assert 'preámbulos' in DRAFT_SYSTEM


# ── Título y cuerpo ──────────────────────────────────────────────────────────

def test_split_takes_h1_as_title() -> None:
    assert split_draft('# Mi título\n\nCuerpo del texto.', 'tema') == ('Mi título', 'Cuerpo del texto.')


def test_split_ignores_leading_blank_lines() -> None:
    assert split_draft('\n\n# Título\nCuerpo', 'tema') == ('Título', 'Cuerpo')


def test_split_without_h1_uses_fallback() -> None:
    assert split_draft('Texto sin encabezado.', ' Tema ') == ('Tema', 'Texto sin encabezado.')


def test_split_h2_is_not_a_title() -> None:
    assert split_draft('## Sección\nTexto', 'Tema') == ('Tema', '## Sección\nTexto')


def test_split_empty_h1_uses_fallback() -> None:
    assert split_draft('#  \nCuerpo', 'Tema')[0] == 'Tema'


def test_split_truncates_long_title() -> None:
    title, _ = split_draft('# ' + 'a' * 250 + '\nCuerpo', 'tema')
    assert len(title) == 200


@pytest.mark.parametrize('markdown', ['', '   ', '# Solo título', '# Solo título\n\n  '])
def test_split_without_body_is_invalid(markdown: str) -> None:
    with pytest.raises(AIInvalidOutputError):
        split_draft(markdown, 'tema')


# ── SSE ──────────────────────────────────────────────────────────────────────

def test_sse_event_single_data_line_with_newlines_and_quotes() -> None:
    event = sse_event('chunk', {'text': 'línea "uno"\nlínea dos'})
    assert event.endswith('\n\n')
    lines = event.rstrip('\n').split('\n')
    assert lines[0] == 'event: chunk'
    assert len(lines) == 2 and lines[1].startswith('data: ')
    assert json.loads(lines[1][len('data: '):]) == {'text': 'línea "uno"\nlínea dos'}
