"""E2E: crear blog con IA (FakeProvider) → revisar propuesta → guardar textos → generar borradores."""

import re
import uuid

import pytest
from playwright.sync_api import Page, expect

from utils.ai import AIUnavailableError
from utils.ai.blog_plan import BlogPlan, BlogPlanEntry
from utils.ai.fake import FakeProvider
from utils.site_settings import SiteIdentity, save_site_identity

pytestmark = pytest.mark.e2e


@pytest.fixture(autouse=True)
def restore_identity(e2e_app):
    """La app es común a toda la sesión E2E: deja los textos por defecto al terminar."""
    yield
    with e2e_app.app_context():
        save_site_identity(SiteIdentity())


def _propose(page: Page, fake_ai: FakeProvider, marker: str) -> None:
    fake_ai.queue_structured(BlogPlan(
        name=f'Blog {marker}', description='Huertos en casa', intro='Bienvenida al huerto.',
        entries=[
            BlogPlanEntry(title=f'{marker} {n}', brief='Enfoque', summary='Resumen', tags=['huerto'])
            for n in ('uno', 'dos', 'tres')
        ],
    ))
    page.goto('/admin/')
    page.get_by_role('link', name='Crear blog con IA').click()
    page.get_by_label('¿Qué blog quieres crear?').fill('Huertos urbanos')
    page.get_by_role('button', name='Proponer blog').click()
    expect(page.get_by_text('Propuesta lista con 3 entradas')).to_be_visible(timeout=15000)


def test_blog_plan_review_and_generate(logged_in_page: Page, fake_ai: FakeProvider) -> None:
    page = logged_in_page
    marker = f'E2E-{uuid.uuid4().hex[:8]}'
    _propose(page, fake_ai, marker)
    expect(page.locator('a.brand')).to_contain_text('EdeFrutos Blog')  # aún no ha cambiado nada

    page.get_by_role('button', name='Guardar textos en el blog').click()
    expect(page.get_by_text(f'El blog se llama ahora «Blog {marker}»')).to_have_count(1)

    entries = page.locator('[data-entry]')
    entries.nth(0).get_by_label('Título').fill(f'{marker} editada')
    entries.nth(1).get_by_role('checkbox').uncheck()
    fake_ai.queue_text(['# Otro\n\n', 'Cuerpo uno.'])
    fake_ai.queue_text(['# Otro\n\n', 'Cuerpo tres.'])
    page.get_by_role('button', name='Generar borradores').click()

    expect(page.get_by_text('Borradores guardados: 2 de 2')).to_be_visible(timeout=15000)
    expect(page.get_by_role('link', name=re.compile('Revisar'))).to_have_count(2)
    expect(entries.nth(0).get_by_label('Título')).to_be_disabled()
    expect(entries.nth(1).get_by_label('Título')).to_be_enabled()

    page.goto('/admin/')
    expect(page.get_by_role('row', name=re.compile(f'{marker} editada')).get_by_text('Borrador', exact=True)).to_be_visible()
    expect(page.get_by_role('row', name=re.compile(f'{marker} tres'))).to_have_count(1)
    expect(page.get_by_role('row', name=re.compile(f'{marker} dos'))).to_have_count(0)
    page.goto('/blog')
    expect(page.locator('a.brand')).to_contain_text(f'Blog {marker}')
    expect(page.get_by_text('Bienvenida al huerto.')).to_be_visible()
    expect(page.get_by_text(f'{marker} editada')).to_have_count(0)  # sin publicar


def test_failed_entry_can_be_retried(logged_in_page: Page, fake_ai: FakeProvider) -> None:
    page = logged_in_page
    marker = f'E2E-{uuid.uuid4().hex[:8]}'
    _propose(page, fake_ai, marker)
    page.locator('[data-entry]').nth(2).get_by_role('checkbox').uncheck()

    fake_ai.queue_error(AIUnavailableError())
    fake_ai.queue_text(['# X\n\n', 'Primero.'])
    fake_ai.queue_text(['# X\n\n', 'Segundo.'])
    page.get_by_role('button', name='Generar borradores').click()
    expect(page.get_by_text('Borradores guardados: 1 de 2')).to_be_visible(timeout=15000)
    expect(page.locator('[data-entry]').nth(0)).to_contain_text('No se ha generado')

    page.get_by_role('button', name='Generar borradores').click()
    expect(page.get_by_text('Borradores guardados: 1 de 1')).to_be_visible(timeout=15000)
    page.goto('/admin/')
    expect(page.get_by_role('row', name=re.compile(f'{marker} (uno|dos)'))).to_have_count(2)
