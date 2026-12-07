"""Plantillas de la IA en el admin: formulario, panel y badges (GEN-01, GEN-04, AI-03)."""

from __future__ import annotations

import re
from collections.abc import Generator

import pytest
from flask import Flask

from models import db
from models.post import AI_ASSISTED, AI_GENERATED, Post
from utils.ai import init_ai


@pytest.fixture()
def ai_enabled(app: Flask) -> Generator[None, None, None]:
    """Activa FakeProvider en la app del módulo y la deja como estaba."""
    app.config['AI_PROVIDER'] = 'fake'
    init_ai(app, allow_fake=True)
    yield
    app.config['AI_PROVIDER'] = 'none'
    init_ai(app, allow_fake=True)


def test_post_ai_form_has_no_inline_styles_or_scripts(logged_in_client, ai_enabled) -> None:
    html = logged_in_client.get('/admin/post/ai').get_data(as_text=True)
    assert 'style=' not in html
    assert '<style>' not in html
    scripts = re.findall(r'<script[^>]*>', html)
    ai_scripts = [s for s in scripts if 'admin-ai-draft.js' in s]
    assert len(ai_scripts) == 1 and 'defer' in ai_scripts[0]
    assert not re.search(r'<script[^>]*>\s*\S', html.split('admin-ai-draft.js')[1].split('</main>')[0])


def test_post_ai_form_fields_are_labelled(logged_in_client, ai_enabled) -> None:
    html = logged_in_client.get('/admin/post/ai').get_data(as_text=True)
    for field in ('topic', 'tone', 'length', 'audience', 'instructions'):
        assert f'<label for="{field}"' in html
        assert f'id="{field}"' in html
    assert 'aria-describedby="topic-hint"' in html
    assert 'id="aiDraftStatus" class="ai-draft__status" role="status"' in html
    assert 'role="alert"' in html
    assert 'data-stream-url="/admin/post/ai/stream"' in html
    assert re.search(r'id="aiDraftSubmit"\s*>', html)  # activo


def test_post_ai_form_disabled_explains_reason(logged_in_client) -> None:
    html = logged_in_client.get('/admin/post/ai').get_data(as_text=True)
    assert 'La IA está desactivada (AI_PROVIDER=none).' in html
    assert re.search(r'id="aiDraftSubmit"\s*disabled', html)


def test_dashboard_links_ai_when_enabled(logged_in_client, ai_enabled) -> None:
    html = logged_in_client.get('/admin/').get_data(as_text=True)
    assert 'href="/admin/post/ai"' in html


def test_dashboard_explains_disabled_ai(logged_in_client) -> None:
    html = logged_in_client.get('/admin/').get_data(as_text=True)
    assert 'href="/admin/post/ai"' not in html
    assert 'aria-disabled="true"' in html
    assert 'Nueva entrada con IA<span class="visually-hidden"> (no disponible:' in html


def test_dashboard_badges_for_ai_posts(logged_in_client, app, admin_user) -> None:
    with app.app_context():
        from models.user import User
        admin_id = User.query.filter_by(username='admin').one().id
        for slug, value in (('ia-generada', AI_GENERATED), ('ia-asistida', AI_ASSISTED)):
            db.session.add(Post(title=slug, content='x', slug=slug, user_id=admin_id, ai_assistance=value))
        db.session.commit()
    html = logged_in_client.get('/admin/').get_data(as_text=True)
    assert '<span class="badge badge-ai" title="Borrador generado por IA">IA</span>' in html
    assert '>IA asistida</span>' in html
    assert 'style=' not in html
