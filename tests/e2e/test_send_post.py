"""E2E: enviar una entrada a un destino y reenviarla (SEND-01..03) con WordPress simulado."""

import uuid

import pytest
from playwright.sync_api import Page, expect

from models import db
from models.destination import Destination
from models.post import Post
from utils.destinations.app import get_cipher_status, set_http_client
from utils.destinations.fake import FakeHttpClient

pytestmark = pytest.mark.e2e

BASE = 'https://wp-send.example.com'


def test_send_and_resend_post(logged_in_page: Page, e2e_app) -> None:
    page = logged_in_page
    suffix = uuid.uuid4().hex[:6]
    with e2e_app.app_context():
        cipher = get_cipher_status().cipher
        assert cipher is not None
        db.session.add(Destination(name=f'WP-Envío-{suffix}', base_url=BASE, username='editora',
                                   credential_encrypted=cipher.encrypt('clave app')))
        db.session.commit()
    http = FakeHttpClient()
    http.add_json('POST', f'{BASE}/wp-json/wp/v2/posts', {'id': 77, 'link': f'{BASE}/?p=77', 'status': 'draft'}, status=201)
    http.add_json('POST', f'{BASE}/wp-json/wp/v2/posts/77', {'id': 77, 'link': f'{BASE}/?p=77', 'status': 'draft'})
    set_http_client(e2e_app, http)

    title = f'Envío-E2E-{suffix}'
    page.goto('/admin/post/new')
    page.locator('#title').fill(title)
    page.evaluate("window.postEditor.value('Contenido para enviar.')")
    page.locator('button[name="action"][value="draft"]').click()
    page.locator('tr', has_text=title).get_by_role('link', name=f'Enviar «{title}» a un destino').click()

    page.get_by_label(f'WP-Envío-{suffix}').check()
    page.get_by_role('button', name='Enviar', exact=True).click()
    expect(page.get_by_text('Confirma que has revisado')).to_have_count(0)  # el navegador exige la casilla
    page.get_by_label('He revisado la entrada y quiero enviarla').check()
    page.get_by_role('button', name='Enviar', exact=True).click()
    expect(page.get_by_text('Entrada creada en el destino (#77).').first).to_be_visible()

    page.get_by_label(f'WP-Envío-{suffix}').check()
    expect(page.get_by_text('se actualizará la entrada remota #77')).to_be_visible()
    page.get_by_label('He revisado la entrada y quiero enviarla').check()
    page.get_by_role('button', name='Enviar', exact=True).click()
    expect(page.get_by_text('Entrada actualizada en el destino (#77).').first).to_be_visible()
    expect(page.locator('table').get_by_text('Actualizada', exact=True)).to_be_visible()
    expect(page.locator('table').get_by_text('Creada', exact=True)).to_be_visible()


def test_checkbox_follows_the_chosen_destination(logged_in_page: Page, e2e_app) -> None:
    page = logged_in_page
    suffix = uuid.uuid4().hex[:6]
    with e2e_app.app_context():
        cipher = get_cipher_status().cipher
        assert cipher is not None
        for name, omit in (('Con', True), ('Sin', False)):
            destination = Destination(name=f'{name}-{suffix}', base_url=BASE, username='editora',
                                      credential_encrypted=cipher.encrypt('clave app'))
            destination.omit_repeated_image = omit
            db.session.add(destination)
        post = Post(title=f'Casilla {suffix}', slug=f'casilla-{suffix}', user_id=1,
                    content='![Icono](/static/images/apple-touch-icon.png)\n\nTexto.')
        db.session.add(post)
        db.session.commit()
        post_id = post.id

    page.goto(f'/admin/post/{post_id}/send')
    box = page.get_by_label('No repetir la imagen destacada en el texto')
    page.get_by_label(f'Sin-{suffix}').check()
    expect(box).not_to_be_checked()
    page.get_by_label(f'Con-{suffix}').check()
    expect(box).to_be_checked()
