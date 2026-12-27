"""E2E: buscar desde la portada y abrir la página de una etiqueta."""

import re
import uuid

import pytest
from playwright.sync_api import Page, expect

from models import db
from models.post import Post

pytestmark = pytest.mark.e2e


def test_search_and_open_tag(page: Page, e2e_app, admin_user) -> None:
    word = f'Búsqueda{uuid.uuid4().hex[:8]}'
    with e2e_app.app_context():
        post = Post(title=f'Entrada {word}', content='Texto.', slug=word.lower(), user_id=1, tags=f'{word} Web')
        post.publish()
        db.session.add(post)
        db.session.commit()

    page.goto('/blog')
    page.get_by_role('searchbox', name='Buscar artículos').fill(word.lower().replace('ú', 'u'))
    page.get_by_role('button', name='Buscar').click()
    expect(page).to_have_url(re.compile(r'/buscar\?q='))
    expect(page.get_by_role('link', name=f'Entrada {word}')).to_be_visible()

    tag = page.get_by_role('link', name=f'{word} Web')
    box = tag.bounding_box()
    assert box is not None and box['height'] >= 24
    tag.click()
    expect(page.get_by_role('heading', level=1)).to_have_text(f'Artículos sobre {word} Web')
    expect(page.locator('article')).to_have_count(1)
