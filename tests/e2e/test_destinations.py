"""E2E: alta de un destino WordPress y prueba de conexión con un sitio simulado (DEST-01, DEST-03)."""

import uuid

import pytest
from playwright.sync_api import Page, expect

from utils.destinations.app import set_http_client
from utils.destinations.fake import wordpress_site

pytestmark = pytest.mark.e2e

SECRET = 'e2eX abcd efgh ijkl mnop qrst'


def test_create_destination_and_test_connection(logged_in_page: Page, e2e_app) -> None:
    page = logged_in_page
    name = f'WP-E2E-{uuid.uuid4().hex[:6]}'
    set_http_client(e2e_app, wordpress_site('https://wp-e2e.example.com'))

    page.goto('/admin/')
    page.get_by_role('link', name='Destinos').click()
    page.get_by_role('link', name='Nuevo destino').click()
    page.get_by_label('Nombre *').fill(name)
    page.get_by_label('URL del sitio *').fill('https://wp-e2e.example.com/')
    page.get_by_label('Usuario de WordPress *').fill('editora')
    page.get_by_label('Contraseña de aplicación').fill(SECRET)
    page.get_by_role('button', name='Crear destino').click()

    expect(page.get_by_text(f'Destino "{name}" creado.')).to_be_visible()
    row = page.locator('tr', has_text=name)
    expect(row.get_by_text('Sin probar')).to_be_visible()

    row.get_by_role('button', name=f'Probar conexión con {name}').click()
    expect(page.get_by_text('Conexión correcta como Editora.').first).to_be_visible()
    expect(page.locator('tr', has_text=name).get_by_text('Correcta', exact=True)).to_be_visible()
    assert SECRET not in page.content()

    page.locator('tr', has_text=name).get_by_role('link', name=f'Editar {name}').click()
    expect(page.get_by_label('Contraseña de aplicación')).to_have_value('')
