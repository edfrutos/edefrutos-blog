"""E2E: asistente de IA en el editor (FakeProvider) — propuesta aceptar/descartar y metadatos (GEN-02, GEN-03)."""

import re
import uuid

import pytest
from playwright.sync_api import Page, expect

from utils.ai.assist import PostMetadata
from utils.ai.fake import FakeProvider

pytestmark = pytest.mark.e2e


def _editor_text(page: Page) -> str:
    return page.evaluate('window.postEditor.value()')


def _open_new_post(page: Page, content: str) -> None:
    page.goto('/admin/post/new')
    expect(page.locator('#aiAssist')).to_be_visible()
    page.evaluate('text => window.postEditor.value(text)', content)


def test_discard_keeps_text_and_accept_applies_to_selection(logged_in_page: Page, fake_ai: FakeProvider) -> None:
    page = logged_in_page
    _open_new_post(page, 'Primer párrafo con faltas.\n\nSegundo párrafo intacto.')

    # Descartar: el editor no cambia
    fake_ai.queue_text(['Propuesta ', 'descartada.'])
    page.get_by_role('button', name='Reescribir').click()
    expect(page.locator('#aiProposalText')).to_have_text('Propuesta descartada.', timeout=15000)
    page.get_by_role('button', name='Descartar').click()
    expect(page.locator('#aiProposal')).to_be_hidden()
    assert _editor_text(page) == 'Primer párrafo con faltas.\n\nSegundo párrafo intacto.'
    expect(page.locator('#aiAssisted')).to_have_value('0')

    # Selección del primer párrafo → Corregir → Aceptar con el teclado
    page.evaluate("window.postEditor.codemirror.setSelection({line: 0, ch: 0}, {line: 0, ch: 26})")
    expect(page.locator('#aiAssistScope')).to_contain_text('la selección (26 caracteres)')
    fake_ai.queue_text(['Primer párrafo corregido.'])
    page.get_by_role('button', name='Corregir').click()
    accept = page.get_by_role('button', name='Aceptar')
    expect(accept).to_be_focused(timeout=15000)
    page.keyboard.press('Enter')

    assert _editor_text(page) == 'Primer párrafo corregido.\n\nSegundo párrafo intacto.'
    expect(page.locator('#aiAssisted')).to_have_value('1')
    expect(page.locator('#aiAssistStatus')).to_contain_text('Propuesta aplicada')


def test_changed_text_is_not_overwritten(logged_in_page: Page, fake_ai: FakeProvider) -> None:
    page = logged_in_page
    _open_new_post(page, 'Texto original.')
    fake_ai.queue_text(['Texto reescrito.'])
    page.get_by_role('button', name='Reescribir').click()
    expect(page.get_by_role('button', name='Aceptar')).to_be_enabled(timeout=15000)

    page.evaluate("window.postEditor.value('Texto editado por el autor.')")
    page.get_by_role('button', name='Aceptar').click()

    expect(page.locator('#aiAssistAlert')).to_contain_text('El texto ha cambiado')
    assert _editor_text(page) == 'Texto editado por el autor.'


def test_metadata_fill_fields_and_post_is_assisted(logged_in_page: Page, fake_ai: FakeProvider) -> None:
    page = logged_in_page
    title = f'Meta-E2E-{uuid.uuid4().hex[:8]}'
    _open_new_post(page, '# Algo\n\nUn artículo sobre Flask y Gunicorn.')
    fake_ai.queue_structured(PostMetadata(
        title=title, meta_description='Cómo desplegar Flask con Gunicorn.', tags=['Flask', 'Gunicorn'],
    ))

    page.get_by_role('button', name='Proponer metadatos').click()
    expect(page.locator('#aiMetaTitle')).to_have_text(title, timeout=15000)
    expect(page.locator('#title')).to_have_value('')  # nada cambia hasta "Usar"

    page.get_by_role('button', name='Usar todas').click()
    expect(page.locator('#title')).to_have_value(title)
    expect(page.locator('#summary')).to_have_value('Cómo desplegar Flask con Gunicorn.')
    expect(page.locator('#tags')).to_have_value('flask, gunicorn')
    expect(page.locator('#title')).to_be_focused()

    page.locator('button[name="action"][value="draft"]').click()
    expect(page).to_have_url(re.compile(r'/admin/?$'))
    row = page.locator('tr', has_text=title)
    expect(row.get_by_text('IA asistida')).to_be_visible()


def test_assist_error_shows_alert(logged_in_page: Page, fake_ai: FakeProvider) -> None:
    page = logged_in_page
    _open_new_post(page, 'Texto.')
    fake_ai.queue_text(['parcial'], stop_reason='refusal')
    page.get_by_role('button', name='Resumir').click()
    expect(page.locator('#aiAssistAlert')).to_be_visible(timeout=15000)
    expect(page.locator('#aiProposal')).to_be_hidden()
    assert _editor_text(page) == 'Texto.'
