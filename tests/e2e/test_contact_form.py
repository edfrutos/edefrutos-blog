"""E2E: formulario de contacto con CSRF y mail mockeado."""

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e


def test_contact_form_success(page: Page, mail_capture: list) -> None:
    page.goto('/contacto')
    page.get_by_label('Nombre').fill('Visitante E2E')
    page.get_by_label('Email').fill('visitor@example.com')
    page.get_by_label('Asunto').fill('Consulta E2E automatizada')
    page.get_by_label('Mensaje').fill('Mensaje de prueba con más de diez caracteres.')
    page.get_by_role('button', name='Enviar mensaje').click()
    expect(page.locator('.flash.success')).to_contain_text('Tu mensaje ha sido enviado')
    assert len(mail_capture) == 1
    assert mail_capture[0]['context'] == 'contact_form'
    assert 'contact-admin@localhost' in mail_capture[0]['recipients']
