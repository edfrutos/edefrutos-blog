"""Plantilla del editor: panel del asistente de IA (GEN-02, GEN-03)."""

from __future__ import annotations

import re
from collections.abc import Generator

import pytest
from flask import Flask

from utils.ai import init_ai


@pytest.fixture()
def ai_enabled(app: Flask) -> Generator[None, None, None]:
    """Activa FakeProvider en la app del módulo y la deja como estaba."""
    app.config['AI_PROVIDER'] = 'fake'
    init_ai(app, allow_fake=True)
    yield
    app.config['AI_PROVIDER'] = 'none'
    init_ai(app, allow_fake=True)


def _panel(html: str) -> str:
    start = html.index('id="aiAssist"')
    return html[start:html.index('</section>', start)]


def test_assist_panel_has_no_inline_styles_and_external_script(logged_in_client, ai_enabled) -> None:
    html = logged_in_client.get('/admin/post/new').get_data(as_text=True)
    assert 'style=' not in _panel(html)
    scripts = [s for s in re.findall(r'<script[^>]*>', html) if 'admin-ai-assist.js' in s]
    assert len(scripts) == 1 and 'defer' in scripts[0]
    assert 'window.postEditor = easyMDE' in html


def test_assist_panel_structure_when_enabled(logged_in_client, ai_enabled) -> None:
    html = logged_in_client.get('/admin/post/new').get_data(as_text=True)
    panel = _panel(html)
    assert re.search(r'<section[^>]*id="aiAssist"[^>]*hidden', html)  # el JS lo muestra
    assert 'data-assist-url="/admin/post/ai/assist"' in html
    assert 'data-metadata-url="/admin/post/ai/metadata"' in html
    assert 'name="ai_assisted" id="aiAssisted" value="0"' in html
    for action, label in (('rewrite', 'Reescribir'), ('summarize', 'Resumir'), ('correct', 'Corregir')):
        assert re.search(rf'data-assist-action="{action}"\s+aria-describedby="aiAssistScope"\s*>{label}<', panel)
    assert 'id="aiAssistStatus" class="ai-draft__status" role="status"' in panel
    assert 'id="aiAssistAlert" class="flash error" role="alert" hidden' in panel
    assert 'id="aiProposalAccept" disabled>Aceptar' in panel
    assert '>Descartar<' in panel
    assert '>Proponer metadatos<' in panel
    assert 'Usar todas' in panel
    assert 'La IA está desactivada' not in panel


def test_assist_panel_disabled_explains_reason(logged_in_client) -> None:
    html = logged_in_client.get('/admin/post/new').get_data(as_text=True)
    panel = _panel(html)
    assert 'La IA está desactivada (AI_PROVIDER=none).' in panel
    assert re.search(r'data-assist-action="rewrite"\s+aria-describedby="aiAssistScope"\s+disabled', panel)
    assert re.search(r'id="aiMetadataButton"\s+disabled', panel)


def test_assist_panel_on_edit_page(logged_in_client, ai_enabled, app: Flask) -> None:
    from models import db
    from models.post import Post
    from models.user import User

    with app.app_context():
        admin = db.session.query(User).filter_by(is_admin=True).first()
        assert admin is not None
        post = Post(title='Con panel', content='Cuerpo', slug='con-panel-asistente', user_id=admin.id)
        db.session.add(post)
        db.session.commit()
        post_id = post.id
    html = logged_in_client.get(f'/admin/post/{post_id}/edit').get_data(as_text=True)
    assert 'id="aiAssist"' in html
