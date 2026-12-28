"""Integración: crear blog con IA y ajustes del blog, con FakeProvider."""

from __future__ import annotations

import time
from collections.abc import Generator
from typing import Any

import pytest
from flask import Flask
from flask.testing import FlaskClient
from sqlalchemy.exc import OperationalError

import utils.rate_limit as rl
import views.blog_ai as blog_ai_view
from models import db
from models.post import AI_GENERATED, Post
from models.user import User
from tests.integration.test_admin_ai_draft import _events, _login, _make_app, _post_count
from config.config import Config
from utils.ai import AIRateLimitError
from utils.ai.blog_plan import BlogPlan, BlogPlanEntry
from utils.ai.fake import FakeProvider
from utils.site_settings import SiteIdentity, get_site_identity

PAGE, PLAN, ENTRY, SETTINGS = '/admin/blog/ai', '/admin/blog/ai/plan', '/admin/blog/ai/entry', '/admin/blog/settings'
ENTRY_FORM = {'title': 'Riego en verano', 'brief': 'Cuándo regar', 'summary': 'Guía de riego', 'tags': 'riego, verano'}
IDENTITY = {'name': 'Verde en casa', 'description': 'Huertos urbanos', 'intro': 'Bienvenida <b>aquí</b>'}


def _plan(**kwargs: Any) -> BlogPlan:
    return BlogPlan(**{
        'name': 'Verde en casa', 'description': 'Huertos', 'intro': 'Hola',
        'entries': [
            BlogPlanEntry(title=title, brief='Enfoque', summary='Resumen', tags=['huerto'])
            for title in ('Primera <script>', 'Segunda', 'Tercera')
        ], **kwargs})


@pytest.fixture(autouse=True)
def _no_limits() -> Generator[None, None, None]:
    rl.clear_rate_limits()
    yield
    rl.clear_rate_limits()


@pytest.fixture()
def ai_app() -> Flask:
    return _make_app()


@pytest.fixture()
def fake(ai_app: Flask) -> FakeProvider:
    provider = ai_app.extensions['ai_provider']
    assert isinstance(provider, FakeProvider)
    return provider


@pytest.fixture()
def admin(ai_app: Flask) -> FlaskClient:
    client = ai_app.test_client()
    _login(client)
    return client


def _sse(body: str) -> list[tuple[str, dict[str, Any]]]:
    return _events(body.replace(blog_ai_view.HEARTBEAT, ''))


# ── Propuesta ────────────────────────────────────────────────────────────────

def test_plan_returns_escaped_form_and_saves_nothing(
    ai_app: Flask, fake: FakeProvider, admin: FlaskClient
) -> None:
    fake.queue_structured(_plan())
    before = _post_count(ai_app)

    response = admin.post(PLAN, data={'prompt': 'Huertos', 'count': '3'})

    assert response.mimetype == 'text/event-stream'
    [(name, data)] = _sse(response.get_data(as_text=True))
    assert name == 'done' and data['entries'] == 3
    assert 'value="Verde en casa"' in data['html'] and data['html'].count('data-entry>') == 3
    assert '<script>' not in data['html']
    assert _post_count(ai_app) == before
    with ai_app.app_context():
        assert get_site_identity() == SiteIdentity()


def test_plan_sends_heartbeats_while_waiting(
    fake: FakeProvider, admin: FlaskClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(blog_ai_view, 'HEARTBEAT_SECONDS', 0.02)
    original = fake.generate_structured

    def slow(request: Any) -> Any:
        time.sleep(0.2)
        return original(request)

    monkeypatch.setattr(fake, 'generate_structured', slow)
    fake.queue_structured(_plan())
    body = admin.post(PLAN, data={'prompt': 'Huertos'}).get_data(as_text=True)
    assert body.count(blog_ai_view.HEARTBEAT) >= 3
    assert _sse(body)[-1][0] == 'done'


@pytest.mark.parametrize('queue', [
    lambda f: f.queue_error(AIRateLimitError()),
    lambda f: f.queue_structured(_plan(entries=[])),
    lambda f: None,  # respuesta no válida
])
def test_plan_errors_are_reported(fake: FakeProvider, admin: FlaskClient, queue: Any) -> None:
    queue(fake)
    events = _sse(admin.post(PLAN, data={'prompt': 'Huertos'}).get_data(as_text=True))
    assert [name for name, _ in events] == ['error']
    assert events[0][1]['message']


def test_plan_validation(admin: FlaskClient, fake: FakeProvider) -> None:
    response = admin.post(PLAN, data={'prompt': ''})
    assert response.status_code == 400 and response.get_json()['errors']
    assert not fake.calls


# ── Entradas ─────────────────────────────────────────────────────────────────

def test_entry_saved_as_unpublished_draft(ai_app: Flask, fake: FakeProvider, admin: FlaskClient) -> None:
    fake.queue_text(['# Otro título de la IA\n\n', 'Cuerpo.'])
    body = admin.post(ENTRY, data={**ENTRY_FORM, 'other_title': ['Macetas', 'Plagas']}).get_data(as_text=True)
    name, data = _events(body)[-1]
    assert name == 'done'
    with ai_app.app_context():
        post = db.session.get(Post, data['post_id'])
        assert post is not None
        assert (post.title, post.content) == ('Riego en verano', 'Cuerpo.')
        assert (post.summary, post.tags) == ('Guía de riego', 'riego, verano')
        assert post.is_published is False and post.published_at is None
        assert post.ai_assistance == AI_GENERATED
    assert '- Macetas\n- Plagas' in fake.calls[-1].prompt
    assert 'Riego en verano' not in ai_app.test_client().get('/blog').get_data(as_text=True)


def test_entry_failure_saves_nothing(ai_app: Flask, fake: FakeProvider, admin: FlaskClient) -> None:
    before = _post_count(ai_app)
    fake.queue_text(['# T\n\nA medias'], stop_reason='max_tokens')
    assert _events(admin.post(ENTRY, data=ENTRY_FORM).get_data(as_text=True))[-1][0] == 'error'
    assert admin.post(ENTRY, data={'title': ''}).status_code == 400
    assert _post_count(ai_app) == before


# ── Permisos y límites ───────────────────────────────────────────────────────

def test_only_admins(ai_app: Flask, fake: FakeProvider) -> None:
    with ai_app.app_context():
        user = User.create_user(username='lectora', email='lectora@example.com', password='Clave-1234')
        user.is_approved = True
        db.session.add(user)
        db.session.commit()
    anonymous, reader = ai_app.test_client(), ai_app.test_client()
    _login(reader, 'lectora', 'Clave-1234')
    for url in (PAGE, SETTINGS):
        assert anonymous.get(url).status_code == 302
        assert reader.get(url).status_code == 403
    for url in (PLAN, ENTRY, SETTINGS):
        assert anonymous.post(url, data=ENTRY_FORM).status_code == 302
        assert reader.post(url, data=ENTRY_FORM).status_code == 403
    assert not fake.calls


def test_csrf_required() -> None:
    client = _make_app(csrf=True).test_client()
    for url in (PLAN, ENTRY, SETTINGS):
        assert client.post(url, data=ENTRY_FORM).status_code == 400


def test_rate_limit_is_shared_with_the_rest_of_ai() -> None:
    application = _make_app(AI_RATE_LIMIT_PER_HOUR=2)
    client = application.test_client()
    _login(client)
    client.post(PLAN, data={'prompt': 'x'})
    client.post(ENTRY, data=ENTRY_FORM)
    assert client.post(ENTRY, data=ENTRY_FORM).status_code == 429


def test_disabled_ai() -> None:
    client = _make_app(provider='none').test_client()
    _login(client)
    page = client.get(PAGE)
    assert page.status_code == 200 and 'La IA está desactivada' in page.get_data(as_text=True)
    assert client.post(PLAN, data={'prompt': 'x'}).status_code == 503
    assert client.post(ENTRY, data=ENTRY_FORM).status_code == 503


# ── Ajustes del blog ─────────────────────────────────────────────────────────

def test_settings_change_public_site_and_can_be_reset(admin: FlaskClient) -> None:
    assert 'blog-intro' not in admin.get('/blog').get_data(as_text=True)

    assert admin.post(SETTINGS, data=IDENTITY).status_code == 302
    html = admin.get('/blog').get_data(as_text=True)
    assert '<title>Verde en casa</title>' in html
    assert 'property="og:description" content="Huertos urbanos"' in html
    assert 'Bienvenida &lt;b&gt;aquí&lt;/b&gt;' in html
    assert 'PublicaBlog' not in admin.application.test_client().get('/blog').get_data(as_text=True)
    assert Config.APP_TAGLINE in html  # el nombre de la aplicación, solo en el pie del admin
    assert 'blog-intro' not in admin.get('/blog?page=2').get_data(as_text=True)
    assert 'value="Verde en casa"' in admin.get(SETTINGS).get_data(as_text=True)

    admin.post(SETTINGS, data={'name': ' ', 'description': '', 'intro': ''})
    html = admin.get('/blog').get_data(as_text=True)
    assert '<title>PublicaBlog</title>' in html and 'blog-intro' not in html


def test_settings_json_and_validation(admin: FlaskClient) -> None:
    headers = {'Accept': 'application/json'}
    assert admin.post(SETTINGS, data=IDENTITY, headers=headers).get_json() == {'name': 'Verde en casa'}
    too_long = {**IDENTITY, 'name': 'x' * 81}
    response = admin.post(SETTINGS, data=too_long, headers=headers)
    assert response.status_code == 400 and 'nombre' in response.get_json()['errors'][0]
    page = admin.post(SETTINGS, data=too_long)
    assert page.status_code == 400 and 'x' * 81 in page.get_data(as_text=True)


def test_site_works_if_settings_cannot_be_read(admin: FlaskClient, monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(*_: Any) -> None:
        raise OperationalError('select', {}, Exception('sin tabla'))

    monkeypatch.setattr('utils.site_settings.db.session.get', fail)
    with admin.application.app_context():
        assert get_site_identity() == SiteIdentity()
