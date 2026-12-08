"""Integración: asistente del editor (GEN-02, GEN-03, GEN-04 'assisted') con FakeProvider."""

from __future__ import annotations

import json
from collections.abc import Generator
from typing import Any

import pytest
from flask import Flask
from flask.testing import FlaskClient

from app import create_app
from models import db
from models.post import AI_ASSISTED, AI_GENERATED, Post
from models.user import User
from tests.conftest import ADMIN_PASSWORD, ADMIN_USERNAME
from tests.integration.conftest import extract_csrf_token
from utils.ai import AIRateLimitError, AIUnavailableError, init_ai
from utils.ai.assist import PostMetadata
from utils.ai.fake import FakeProvider

ASSIST_URL = '/admin/post/ai/assist'
METADATA_URL = '/admin/post/ai/metadata'
ASSIST_FORM = {'action': 'rewrite', 'text': 'Texto original con faltas.'}
METADATA_FORM = {'title': 'Título actual', 'content': '# Algo\n\nCuerpo del artículo sobre Flask.'}


def _make_app(*, provider: str = 'fake', csrf: bool = False, **config: Any) -> Flask:
    application = create_app('testing')
    application.config.update(AI_PROVIDER=provider, WTF_CSRF_ENABLED=csrf, **config)
    init_ai(application, allow_fake=True)
    return application


def _login(client: FlaskClient, username: str = ADMIN_USERNAME, password: str = ADMIN_PASSWORD) -> None:
    response = client.post('/auth/login', data={'username': username, 'password': password})
    assert response.status_code == 302


@pytest.fixture()
def ai_app() -> Generator[Flask, None, None]:
    yield _make_app()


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


def _post_count(application: Flask) -> int:
    with application.app_context():
        return db.session.query(Post).count()


def _events(body: str) -> list[tuple[str, dict[str, Any]]]:
    events: list[tuple[str, dict[str, Any]]] = []
    for block in body.strip().split('\n\n'):
        lines = dict(line.split(': ', 1) for line in block.split('\n'))
        events.append((lines['event'], json.loads(lines['data'])))
    return events


# ── Reescribir / resumir / corregir ──────────────────────────────────────────

def test_assist_streams_proposal_and_saves_nothing(ai_app: Flask, fake: FakeProvider, admin: FlaskClient) -> None:
    fake.queue_text(['```markdown\n', 'Texto ', 'reescrito.', '\n```'])
    before = _post_count(ai_app)

    response = admin.post(ASSIST_URL, data=ASSIST_FORM)

    assert response.status_code == 200
    assert response.mimetype == 'text/event-stream'
    assert response.headers['X-Accel-Buffering'] == 'no'
    events = _events(response.get_data(as_text=True))
    assert [name for name, _ in events] == ['chunk'] * 4 + ['done']
    assert events[-1][1] == {'text': 'Texto reescrito.'}
    assert _post_count(ai_app) == before

    request = fake.calls[-1]
    assert request.operation_name == 'assist_rewrite'
    assert 'Texto original con faltas.' in request.prompt


@pytest.mark.parametrize('action', ['summarize', 'correct'])
def test_assist_other_actions(fake: FakeProvider, admin: FlaskClient, action: str) -> None:
    fake.queue_text(['Resultado.'])
    events = _events(admin.post(ASSIST_URL, data={**ASSIST_FORM, 'action': action}).get_data(as_text=True))
    assert events[-1] == ('done', {'text': 'Resultado.'})
    assert fake.calls[-1].operation_name == f'assist_{action}'


@pytest.mark.parametrize('queue', [
    lambda f: f.queue_text(['parcial'], stop_reason='refusal'),
    lambda f: f.queue_text(['parcial'], stop_reason='max_tokens'),
    lambda f: f.queue_error(AIRateLimitError()),
    lambda f: f.queue_text(['   ']),
])
def test_assist_failures_end_with_error_event(fake: FakeProvider, admin: FlaskClient, queue: Any) -> None:
    queue(fake)
    events = _events(admin.post(ASSIST_URL, data=ASSIST_FORM).get_data(as_text=True))
    name, data = events[-1]
    assert name == 'error'
    assert data['message']
    assert 'done' not in [n for n, _ in events]


def test_assist_invalid_form_returns_400(admin: FlaskClient) -> None:
    response = admin.post(ASSIST_URL, data={'action': 'traducir', 'text': ''})
    assert response.status_code == 400
    assert len(response.get_json()['errors']) == 2


# ── Proponer metadatos ───────────────────────────────────────────────────────

def test_metadata_returns_normalized_suggestion(ai_app: Flask, fake: FakeProvider, admin: FlaskClient) -> None:
    fake.queue_structured(PostMetadata(
        title='Flask en producción',
        meta_description=' '.join(['descripción'] * 30),
        tags=['Flask', 'flask', 'Gunicorn, Nginx'],
    ))
    before = _post_count(ai_app)

    response = admin.post(METADATA_URL, data=METADATA_FORM)

    assert response.status_code == 200
    body = response.get_json()
    assert body['title'] == 'Flask en producción'
    assert len(body['meta_description']) <= 160
    assert body['tags'] == 'flask, gunicorn nginx'
    assert fake.calls[-1].operation_name == 'metadata'
    assert 'Título actual:\nTítulo actual' in fake.calls[-1].prompt
    assert _post_count(ai_app) == before


def test_metadata_invalid_output_returns_502(fake: FakeProvider, admin: FlaskClient) -> None:
    # Sin respuesta encolada, FakeProvider lanza AIInvalidOutputError
    response = admin.post(METADATA_URL, data=METADATA_FORM)
    assert response.status_code == 502
    assert 'formato inesperado' in response.get_json()['error']


def test_metadata_provider_error_returns_502(fake: FakeProvider, admin: FlaskClient) -> None:
    fake.queue_error(AIUnavailableError())
    response = admin.post(METADATA_URL, data=METADATA_FORM)
    assert response.status_code == 502
    assert response.get_json()['error'] == AIUnavailableError.default_message


def test_metadata_invalid_form_returns_400(admin: FlaskClient) -> None:
    response = admin.post(METADATA_URL, data={'title': '', 'content': ' '})
    assert response.status_code == 400
    assert response.get_json()['errors'] == ['Escribe el contenido antes de pedir metadatos.']


# ── Marca 'assisted' (GEN-04) ────────────────────────────────────────────────

def test_new_post_with_accepted_proposal_is_assisted(ai_app: Flask, admin: FlaskClient) -> None:
    admin.post('/admin/post/new', data={
        'title': 'Asistida nueva', 'content': 'Cuerpo', 'action': 'draft', 'ai_assisted': '1',
    })
    admin.post('/admin/post/new', data={'title': 'Sin IA', 'content': 'Cuerpo', 'action': 'draft'})
    with ai_app.app_context():
        assisted = db.session.query(Post).filter_by(title='Asistida nueva').one()
        plain = db.session.query(Post).filter_by(title='Sin IA').one()
        assert assisted.ai_assistance == AI_ASSISTED
        assert plain.ai_assistance is None


def test_edit_marks_assisted_but_keeps_generated(ai_app: Flask, admin: FlaskClient) -> None:
    with ai_app.app_context():
        admin_id = db.session.query(User).filter_by(username=ADMIN_USERNAME).one().id
        plain = Post(title='Manual', content='C', slug='manual-x', user_id=admin_id)
        generated = Post(title='Generada', content='C', slug='generada-x', user_id=admin_id,
                         ai_assistance=AI_GENERATED)
        db.session.add_all([plain, generated])
        db.session.commit()
        plain_id, generated_id = plain.id, generated.id

    form = {'content': 'Nuevo', 'action': 'draft', 'ai_assisted': '1'}
    admin.post(f'/admin/post/{plain_id}/edit', data={**form, 'title': 'Manual'})
    admin.post(f'/admin/post/{generated_id}/edit', data={**form, 'title': 'Generada'})

    with ai_app.app_context():
        assert db.session.get(Post, plain_id).ai_assistance == AI_ASSISTED  # type: ignore[union-attr]
        assert db.session.get(Post, generated_id).ai_assistance == AI_GENERATED  # type: ignore[union-attr]


# ── IA desactivada, acceso, CSRF y límite ────────────────────────────────────

def test_disabled_ai_returns_503() -> None:
    application = _make_app(provider='none')
    client = application.test_client()
    _login(client)
    for url, form in ((ASSIST_URL, ASSIST_FORM), (METADATA_URL, METADATA_FORM)):
        response = client.post(url, data=form)
        assert response.status_code == 503
        assert response.get_json()['error']


def test_anonymous_and_non_admin_rejected(ai_app: Flask) -> None:
    anonymous = ai_app.test_client().post(ASSIST_URL, data=ASSIST_FORM)
    assert anonymous.status_code == 302
    with ai_app.app_context():
        user = User.create_user('lector', 'lector@example.com', 'Segura123!')
        user.is_approved = True
        user.is_active = True
        db.session.add(user)
        db.session.commit()
    client = ai_app.test_client()
    _login(client, 'lector', 'Segura123!')
    assert client.post(ASSIST_URL, data=ASSIST_FORM).status_code == 403
    assert client.post(METADATA_URL, data=METADATA_FORM).status_code == 403


def test_csrf_required() -> None:
    application = _make_app(csrf=True)
    client = application.test_client()
    token = extract_csrf_token(client.get('/auth/login').get_data(as_text=True))
    client.post('/auth/login', data={
        'username': ADMIN_USERNAME, 'password': ADMIN_PASSWORD, 'csrf_token': token,
    })

    assert client.post(ASSIST_URL, data=ASSIST_FORM).status_code == 400
    assert client.post(METADATA_URL, data=METADATA_FORM).status_code == 400
    token = extract_csrf_token(client.get('/admin/post/new').get_data(as_text=True))
    response = client.post(ASSIST_URL, data={**ASSIST_FORM, 'csrf_token': token})
    assert response.status_code == 200


def test_rate_limit_shared_with_other_ai_actions() -> None:
    application = _make_app(AI_RATE_LIMIT_PER_HOUR='2')
    client = application.test_client()
    _login(client)

    assert client.post(ASSIST_URL, data=ASSIST_FORM).status_code == 200
    assert client.post(METADATA_URL, data=METADATA_FORM).status_code == 502  # sin respuesta encolada
    assert client.post(ASSIST_URL, data=ASSIST_FORM).status_code == 429
    assert client.post(METADATA_URL, data=METADATA_FORM).status_code == 429
