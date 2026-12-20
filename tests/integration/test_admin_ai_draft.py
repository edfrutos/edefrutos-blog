"""Integración: nueva entrada con IA (GEN-01, GEN-04, GEN-05) con FakeProvider."""

from __future__ import annotations

import json
from collections.abc import Generator
from typing import Any

import pytest
from flask import Flask
from flask.testing import FlaskClient

from app import create_app
from models import db
from models.post import AI_GENERATED, Post
from models.user import User
from tests.conftest import ADMIN_PASSWORD, ADMIN_USERNAME
from tests.integration.conftest import extract_csrf_token
from utils.ai import AIRateLimitError, init_ai
from utils.ai.fake import FakeProvider
from utils.destinations.app import set_http_client
from utils.destinations.fake import FakeHttpClient
from utils.destinations.http import HttpRequestError, HttpResponse

STREAM_URL = '/admin/post/ai/stream'
FORM_URL = '/admin/post/ai'
FORM = {'topic': 'Gunicorn con hilos', 'tone': 'tecnico', 'length': 'corta'}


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


# ── Streaming ────────────────────────────────────────────────────────────────

def test_stream_saves_unpublished_ai_draft(ai_app: Flask, fake: FakeProvider, admin: FlaskClient) -> None:
    fake.queue_text(['# Hilos en Gunicorn\n\n', 'Primer párrafo.\n\n', '## Detalle\nMás texto.'])
    before = _post_count(ai_app)

    response = admin.post(STREAM_URL, data=FORM)

    assert response.status_code == 200
    assert response.mimetype == 'text/event-stream'
    assert response.headers['X-Accel-Buffering'] == 'no'
    assert response.headers['Cache-Control'] == 'no-cache'
    events = _events(response.get_data(as_text=True))
    assert [name for name, _ in events] == ['chunk', 'chunk', 'chunk', 'done']
    assert ''.join(str(data['text']) for name, data in events if name == 'chunk').startswith('# Hilos')
    done = events[-1][1]
    assert done['edit_url'] == f"/admin/post/{done['post_id']}/edit"

    assert _post_count(ai_app) == before + 1
    with ai_app.app_context():
        post = db.session.get(Post, done['post_id'])
        assert post is not None
        assert post.title == 'Hilos en Gunicorn'
        assert post.content == 'Primer párrafo.\n\n## Detalle\nMás texto.'
        assert post.is_published is False
        assert post.ai_assistance == AI_GENERATED

    request = fake.calls[-1]
    assert 'Gunicorn con hilos' in request.prompt


@pytest.mark.parametrize('queue', [
    lambda f: f.queue_text(['# Título\n\nTexto'], stop_reason='refusal', refusal_category='cyber'),
    lambda f: f.queue_text(['# Título\n\nTexto a medias'], stop_reason='max_tokens'),
    lambda f: f.queue_error(AIRateLimitError()),
    lambda f: f.queue_text(['# Solo título']),
])
def test_stream_failure_reports_error_and_saves_nothing(
    ai_app: Flask, fake: FakeProvider, admin: FlaskClient, queue: Any
) -> None:
    queue(fake)
    before = _post_count(ai_app)

    response = admin.post(STREAM_URL, data=FORM)

    events = _events(response.get_data(as_text=True))
    name, data = events[-1]
    assert name == 'error'
    assert isinstance(data['message'], str) and data['message']
    assert 'done' not in [n for n, _ in events]
    assert _post_count(ai_app) == before


def test_stream_unexpected_exception_saves_nothing(
    ai_app: Flask, fake: FakeProvider, admin: FlaskClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake.queue_text(['# Título\n\nCuerpo'])

    def boom(*_args: Any, **_kwargs: Any) -> None:
        raise RuntimeError('fallo de BD')

    monkeypatch.setattr(db.session, 'commit', boom)
    before = _post_count(ai_app)

    events = _events(admin.post(STREAM_URL, data=FORM).get_data(as_text=True))

    assert events[-1] == ('error', {'message': 'No se ha podido crear el borrador. Inténtalo de nuevo.'})
    monkeypatch.undo()
    assert _post_count(ai_app) == before


def test_client_disconnect_saves_nothing(ai_app: Flask, fake: FakeProvider, admin: FlaskClient) -> None:
    fake.queue_text(['# Título\n\n', 'parte 1 ', 'parte 2'])
    before = _post_count(ai_app)

    response = admin.post(STREAM_URL, data=FORM, buffered=False)
    first = next(iter(response.response))
    assert b'event: chunk' in (first if isinstance(first, bytes) else first.encode())
    response.close()  # el navegador cancela: el generador recibe GeneratorExit

    assert _post_count(ai_app) == before


def test_stream_invalid_form_returns_400_json(admin: FlaskClient) -> None:
    response = admin.post(STREAM_URL, data={'topic': '', 'tone': 'x'})
    assert response.status_code == 400
    errors = response.get_json()['errors']
    assert any('prompt' in e for e in errors)


# ── Sin JavaScript ───────────────────────────────────────────────────────────

def test_form_post_redirects_to_edit_with_notice(ai_app: Flask, fake: FakeProvider, admin: FlaskClient) -> None:
    fake.queue_text(['# Sin JS\n\nCuerpo del borrador.'])

    response = admin.post(FORM_URL, data=FORM)

    assert response.status_code == 302
    edit = admin.get(response.headers['Location'])
    html = edit.get_data(as_text=True)
    assert 'Borrador generado por IA' in html
    assert 'Sin JS' in html


def test_form_post_error_flashes_and_keeps_values(ai_app: Flask, fake: FakeProvider, admin: FlaskClient) -> None:
    fake.queue_text(['# T\n\nX'], stop_reason='refusal')
    before = _post_count(ai_app)

    response = admin.post(FORM_URL, data=FORM)

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert 'class="flash error"' in html
    assert 'value="Gunicorn con hilos"' in html
    assert _post_count(ai_app) == before


def test_form_post_invalid_returns_400(admin: FlaskClient) -> None:
    response = admin.post(FORM_URL, data={'topic': ''})
    assert response.status_code == 400
    assert 'Escribe un prompt, una URL de referencia o un contexto' in response.get_data(as_text=True)


def test_notice_disappears_after_publishing(ai_app: Flask, fake: FakeProvider, admin: FlaskClient) -> None:
    fake.queue_text(['# Publicable\n\nCuerpo.'])
    post_id = _events(admin.post(STREAM_URL, data=FORM).get_data(as_text=True))[-1][1]['post_id']
    with ai_app.app_context():
        post = db.session.get(Post, post_id)
        assert post is not None
        post.publish()
        db.session.commit()

    html = admin.get(f'/admin/post/{post_id}/edit').get_data(as_text=True)
    assert 'Borrador generado por IA' not in html


# ── IA desactivada ───────────────────────────────────────────────────────────

def test_disabled_ai_shows_reason_and_rejects_stream() -> None:
    application = _make_app(provider='none')
    client = application.test_client()
    _login(client)

    page = client.get(FORM_URL).get_data(as_text=True)
    assert 'IA' in page and 'disabled' in page
    response = client.post(STREAM_URL, data=FORM)
    assert response.status_code == 503
    assert response.get_json()['error']


# ── Acceso, CSRF y límite ────────────────────────────────────────────────────

def test_anonymous_redirected_to_login(ai_app: Flask) -> None:
    response = ai_app.test_client().post(STREAM_URL, data=FORM)
    assert response.status_code == 302
    assert '/auth/login' in response.headers['Location']


def test_non_admin_forbidden(ai_app: Flask) -> None:
    with ai_app.app_context():
        user = User.create_user('lectora', 'lectora@example.com', 'Segura123!')
        user.is_approved = True
        user.is_active = True
        db.session.add(user)
        db.session.commit()
    client = ai_app.test_client()
    _login(client, 'lectora', 'Segura123!')
    assert client.get(FORM_URL).status_code == 403
    assert client.post(STREAM_URL, data=FORM).status_code == 403


def test_csrf_required() -> None:
    application = _make_app(csrf=True)
    client = application.test_client()
    token = extract_csrf_token(client.get('/auth/login').get_data(as_text=True))
    response = client.post(
        '/auth/login',
        data={'username': ADMIN_USERNAME, 'password': ADMIN_PASSWORD, 'csrf_token': token},
    )
    assert response.status_code == 302

    assert client.post(STREAM_URL, data=FORM).status_code == 400
    token = extract_csrf_token(client.get(FORM_URL).get_data(as_text=True))
    response = client.post(STREAM_URL, data={**FORM, 'csrf_token': token})
    assert response.status_code == 200
    assert response.mimetype == 'text/event-stream'


def test_rate_limit_per_user_does_not_affect_contact() -> None:
    application = _make_app(AI_RATE_LIMIT_PER_HOUR='2')
    client = application.test_client()
    _login(client)

    assert client.post(STREAM_URL, data=FORM).status_code == 200
    assert client.post(FORM_URL, data=FORM).status_code == 302
    assert client.post(STREAM_URL, data=FORM).status_code == 429
    assert client.get(FORM_URL).status_code == 200  # GET no consume límite

    contact = client.post('/contacto', data={
        'name': 'Ana', 'email': 'ana@example.com', 'subject': 'Hola', 'message': 'Mensaje de prueba suficiente.',
    })
    assert contact.status_code != 429


def test_rate_limit_without_js_keeps_form_and_explains_ai_limit() -> None:
    application = _make_app(AI_RATE_LIMIT_PER_HOUR='1')
    client = application.test_client()
    _login(client)
    assert client.post(FORM_URL, data=FORM).status_code == 302

    response = client.post(FORM_URL, data={**FORM, 'topic': 'Tema que no se pierde'})

    assert response.status_code == 429
    html = response.get_data(as_text=True)
    assert 'límite de peticiones de IA por hora' in html
    assert 'demasiados mensajes' not in html
    assert 'Tema que no se pierde' in html


# ── Prompt, URL y contexto (GEN-06) ──────────────────────────────────────────

SOURCE = 'https://docs.example.com/gunicorn'
SOURCE_HTML = (
    '<html><head><title>Docs</title></head><body><nav>Menú</nav><article><h1>Workers de Gunicorn</h1>'
    '<p>' + 'Gunicorn admite workers síncronos y gthread con varios hilos. ' * 6 + '</p></article></body></html>'
).encode()


def _site(ai_app: Flask, response: HttpResponse | HttpRequestError | None = None) -> FakeHttpClient:
    http = FakeHttpClient()
    http.add('GET', SOURCE, response or HttpResponse(status=200, body=SOURCE_HTML,
                                                     headers={'content-type': 'text/html; charset=utf-8'}))
    set_http_client(ai_app, http)
    return http


def test_stream_with_url_uses_page_text(ai_app: Flask, fake: FakeProvider, admin: FlaskClient) -> None:
    http = _site(ai_app)
    fake.queue_text(['# Hilos en Gunicorn\n\nCuerpo.\n\n## Fuente\n' + SOURCE])

    response = admin.post(STREAM_URL, data={'instructions': 'Explica los workers', 'source_url': SOURCE})

    assert response.status_code == 200
    assert [e for e, _ in _events(response.get_data(as_text=True))][-1] == 'done'
    assert [r.url for r in http.requests] == [SOURCE]
    [request] = fake.calls
    assert f'<pagina_web url="{SOURCE}" titulo="Workers de Gunicorn">' in request.prompt
    assert 'workers síncronos y gthread' in request.prompt and 'Menú' not in request.prompt
    assert 'Explica los workers' in request.prompt
    with ai_app.app_context():
        post = db.session.query(Post).order_by(Post.id.desc()).first()
        assert post is not None and post.title == 'Hilos en Gunicorn' and not post.is_published


def test_stream_url_error_returns_400_without_calling_ai(ai_app: Flask, fake: FakeProvider, admin: FlaskClient) -> None:
    _site(ai_app, HttpResponse(status=404, body=b'no'))
    response = admin.post(STREAM_URL, data={'source_url': SOURCE})
    assert response.status_code == 400
    assert response.get_json()['errors'] == ['URL de referencia: la página no existe.']
    assert fake.calls == []


def test_stream_internal_url_rejected_without_request(ai_app: Flask, fake: FakeProvider, admin: FlaskClient) -> None:
    http = _site(ai_app)
    response = admin.post(STREAM_URL, data={'source_url': 'https://127.0.0.1/admin'})
    assert response.status_code == 400
    assert 'interna' in response.get_json()['errors'][0]
    assert http.requests == [] and fake.calls == []


def test_stream_with_context_only(ai_app: Flask, fake: FakeProvider, admin: FlaskClient) -> None:
    fake.queue_text(['Cuerpo sin título.'])
    response = admin.post(STREAM_URL, data={'context': 'Notas: usar --threads 4'})
    assert [e for e, _ in _events(response.get_data(as_text=True))][-1] == 'done'
    assert '<contexto_del_autor>\nNotas: usar --threads 4\n</contexto_del_autor>' in fake.calls[0].prompt
    with ai_app.app_context():
        post = db.session.query(Post).order_by(Post.id.desc()).first()
        assert post is not None and post.title == 'Borrador'


def test_form_post_url_error_keeps_values(ai_app: Flask, fake: FakeProvider, admin: FlaskClient) -> None:
    _site(ai_app, HttpRequestError('timeout', 'El sitio no ha respondido a tiempo.'))
    response = admin.post(FORM_URL, data={'source_url': SOURCE, 'context': 'Mis notas <b>', 'instructions': 'Hazlo breve'})
    assert response.status_code == 400
    html = response.get_data(as_text=True)
    assert 'URL de referencia: El sitio no ha respondido a tiempo.' in html
    assert f'value="{SOURCE}"' in html and 'Mis notas &lt;b&gt;</textarea>' in html and 'Hazlo breve</textarea>' in html
    assert fake.calls == []


def test_form_shows_prompt_url_and_context_fields(admin: FlaskClient) -> None:
    html = admin.get(FORM_URL).get_data(as_text=True)
    assert 'Prompt y directrices' in html and 'name="source_url"' in html and 'name="context"' in html
    assert 'maxlength="50000"' in html and 'maxlength="5000"' in html
    assert 'name="topic"' in html and 'id="topic" name="topic" value="" maxlength="300" required' not in html
