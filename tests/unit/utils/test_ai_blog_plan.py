"""Unit: propuesta de blog con IA — validación, límites y prompts."""

from __future__ import annotations

import pytest

from utils.ai.base import AIInvalidOutputError
from utils.ai.blog_plan import (
    BRIEF_MAX, ENTRIES_DEFAULT, TAGS_CSV_MAX, BlogPlan, BlogPlanEntry, EntryOptions, PlanOptions,
    build_entry_request, build_plan_request, normalize_plan, parse_entry_form, parse_plan_form, tags_to_csv,
)


def _entry(title: str, **kwargs: object) -> BlogPlanEntry:
    data: dict[str, object] = {'brief': 'Enfoque', 'summary': 'Resumen', 'tags': ['huerto'], **kwargs}
    return BlogPlanEntry.model_validate({'title': title, **data})


def _plan(entries: list[BlogPlanEntry], **kwargs: str) -> BlogPlan:
    return BlogPlan(**{'name': 'Verde', 'description': 'Desc', 'intro': 'Hola', **kwargs}, entries=entries)


def test_parse_plan_defaults() -> None:
    options = parse_plan_form({'prompt': '  Huertos  '})
    assert isinstance(options, PlanOptions)
    assert options.count == ENTRIES_DEFAULT
    assert options.draft.instructions == 'Huertos'
    assert options.draft.length == 'media'


@pytest.mark.parametrize('form, fragment', [
    ({}, 'Describe en el prompt'),
    ({'prompt': 'x', 'count': '2'}, 'entre 3 y 10'),
    ({'prompt': 'x', 'count': '11'}, 'entre 3 y 10'),
    ({'prompt': 'x', 'count': 'abc'}, 'entre 3 y 10'),
    ({'prompt': 'x' * 5001}, 'prompt no puede superar'),
    ({'prompt': 'x', 'tone': 'raro'}, 'tono'),
])
def test_parse_plan_errors(form: dict[str, str], fragment: str) -> None:
    errors = parse_plan_form(form)
    assert isinstance(errors, list) and len(errors) == 1
    assert fragment in errors[0]


def test_plan_request_includes_brief() -> None:
    options = parse_plan_form({'prompt': 'Huertos', 'count': '4', 'audience': 'principiantes'})
    assert isinstance(options, PlanOptions)
    request = build_plan_request(options)
    assert request.output_model is BlogPlan
    for text in ('Huertos', 'Número de entradas: 4', 'principiantes'):
        assert text in request.prompt


def test_normalize_drops_empty_and_repeated_and_caps_count() -> None:
    plan = normalize_plan(_plan([_entry('Uno'), _entry('  '), _entry('UNO'), _entry('Dos'), _entry('Tres')]), 2)
    assert [entry.title for entry in plan.entries] == ['Uno', 'Dos']


def test_normalize_applies_limits() -> None:
    plan = normalize_plan(_plan(
        [_entry('T' * 300, brief='palabra ' * 400, summary='s ' * 200, tags=['A,B', 'a b', '#X'])],
        name='«Mi blog»', description='d ' * 200, intro='i ' * 2000,
    ), 5)
    entry = plan.entries[0]
    assert plan.name == 'Mi blog'
    assert len(plan.description) <= 160 and len(plan.intro) <= 1000
    assert len(entry.title) == 200 and len(entry.brief) <= BRIEF_MAX and len(entry.summary) <= 160
    assert entry.tags == ['a b', 'x']


@pytest.mark.parametrize('plan', [_plan([]), _plan([_entry('Uno')], name=' ')])
def test_normalize_rejects_useless_plan(plan: BlogPlan) -> None:
    with pytest.raises(AIInvalidOutputError):
        normalize_plan(plan, 5)


def test_tags_csv_fits_column() -> None:
    csv = tags_to_csv([f'{i}' + 'x' * 39 for i in range(6)])
    assert len(csv) <= TAGS_CSV_MAX
    assert len(csv.split(', ')) == 4


def test_entry_request_carries_blog_context() -> None:
    options = parse_entry_form({
        'title': 'Riego en verano', 'brief': 'Cuándo regar', 'summary': 'Guía', 'tags': 'Riego, riego, Verano',
        'prompt': 'Un blog de huertos', 'blog_name': 'Verde', 'blog_description': 'Huertos en casa',
    }, ['Macetas', ' '])
    assert isinstance(options, EntryOptions)
    assert options.tags == 'riego, verano'
    request = build_entry_request(options)
    for text in ('Nombre: Verde', 'Un blog de huertos', '- Macetas', 'Riego en verano', 'Cuándo regar'):
        assert text in request.prompt
    assert 'blog técnico' not in request.system


@pytest.mark.parametrize('form, fragment', [
    ({'brief': 'x'}, 'necesita un título'),
    ({'title': 'x' * 201}, 'título no puede superar'),
    ({'title': 'x', 'brief': 'b' * 1001}, 'enfoque no puede superar'),
    ({'title': 'x', 'prompt': 'b' * 5001}, 'prompt no puede superar'),
    ({'title': 'x', 'length': 'enorme'}, 'extensión'),
])
def test_parse_entry_errors(form: dict[str, str], fragment: str) -> None:
    errors = parse_entry_form(form)
    assert isinstance(errors, list) and fragment in errors[0]


def test_entry_without_brief_is_valid() -> None:
    options = parse_entry_form({'title': 'Solo título'})
    assert isinstance(options, EntryOptions)
    assert 'Directrices del autor' not in build_entry_request(options).prompt
