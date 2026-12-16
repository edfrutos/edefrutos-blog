"""E2E: borrador con IA (FakeProvider) → revisar → publicar → visible en /blog (GEN-01)."""

import re
import uuid

import pytest
from playwright.sync_api import Page, expect

from utils.ai.fake import FakeProvider

pytestmark = pytest.mark.e2e


def _open_ai_form(page: Page) -> None:
    page.goto('/admin/')
    page.get_by_role('link', name='Nueva entrada con IA').click()
    expect(page).to_have_url(re.compile(r'/admin/post/ai$'))
    page.get_by_label('Prompt y directrices').fill('Tutorial breve con un ejemplo de configuración')
    page.get_by_label('Contexto').fill('Notas: gunicorn --workers 2 --threads 4')


def test_ai_draft_generate_review_publish(logged_in_page: Page, fake_ai: FakeProvider) -> None:
    title = f'IA-E2E-{uuid.uuid4().hex[:8]}'
    fake_ai.queue_text([f'# {title}\n\n', 'Párrafo generado ', 'por la IA.'])

    _open_ai_form(logged_in_page)
    logged_in_page.get_by_role('button', name='Generar borrador').click()

    expect(logged_in_page).to_have_url(re.compile(r'/admin/post/\d+/edit'), timeout=15000)
    expect(logged_in_page.get_by_text('Borrador generado por IA')).to_be_visible()
    prompt = fake_ai.calls[-1].prompt
    assert 'Tutorial breve' in prompt and '<contexto_del_autor>\nNotas: gunicorn --workers 2 --threads 4' in prompt
    expect(logged_in_page.locator('#title')).to_have_value(title)
    expect(logged_in_page.locator('.CodeMirror')).to_contain_text('Párrafo generado por la IA.', timeout=15000)

    logged_in_page.locator('button[name="action"][value="publish"]').click()
    expect(logged_in_page).to_have_url(re.compile(r'/admin'))
    logged_in_page.goto('/blog')
    expect(logged_in_page.get_by_role('link', name=title)).to_be_visible()


def test_ai_draft_refusal_shows_alert_and_saves_nothing(logged_in_page: Page, fake_ai: FakeProvider) -> None:
    marker = f'RECHAZO-{uuid.uuid4().hex[:8]}'
    fake_ai.queue_text([f'# {marker}\n\n', 'texto'], stop_reason='refusal')

    _open_ai_form(logged_in_page)
    logged_in_page.get_by_role('button', name='Generar borrador').click()

    alert = logged_in_page.locator('#aiDraftAlert')
    expect(alert).to_be_visible(timeout=15000)
    expect(alert).not_to_be_empty()
    expect(logged_in_page.locator('#aiDraftPreview')).to_contain_text(marker)  # fragmentos pintados
    expect(logged_in_page).to_have_url(re.compile(r'/admin/post/ai$'))
    expect(logged_in_page.get_by_role('button', name='Generar borrador')).to_be_enabled()

    logged_in_page.goto('/admin/')
    expect(logged_in_page.get_by_text(marker)).to_have_count(0)
