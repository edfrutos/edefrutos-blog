"""Fixtures E2E — app testing con CSRF, servidor local efímero y base_url para Playwright."""

from __future__ import annotations

import re
import threading
from collections.abc import Generator

import pytest
from playwright.sync_api import Page, expect
from werkzeug.serving import make_server

from app import create_app
import utils.rate_limit as rl
from models import db
from models.user import User
from utils.ai import init_ai
from utils.ai.fake import FakeProvider
from utils.destinations.app import init_destinations

pytestmark = pytest.mark.e2e

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'  # _seed_admin() en app.py


@pytest.fixture(scope='session')
def e2e_app():
    """App Flask testing con CSRF activo (SQLite en memoria) e IA simulada (FakeProvider)."""
    application = create_app('testing')
    application.config['WTF_CSRF_ENABLED'] = True
    application.config['AI_PROVIDER'] = 'fake'
    init_ai(application, allow_fake=True)
    from cryptography.fernet import Fernet

    application.config['DESTINATION_SECRET_KEY'] = Fernet.generate_key().decode()
    init_destinations(application)
    yield application


@pytest.fixture
def fake_ai(e2e_app) -> FakeProvider:
    """Proveedor de IA simulado del servidor E2E (cada test encola sus respuestas)."""
    provider = e2e_app.extensions['ai_provider']
    assert isinstance(provider, FakeProvider)
    return provider


@pytest.fixture(scope='session')
def live_server(e2e_app) -> Generator[str, None, None]:
    """Servidor Werkzeug en thread con puerto efímero (solo localhost)."""
    server = make_server('127.0.0.1', 0, e2e_app)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f'http://127.0.0.1:{server.server_port}'
    yield base
    server.shutdown()


@pytest.fixture(scope='session')
def browser_context_args(browser_context_args: dict, live_server: str) -> dict:
    """Inyecta base_url para pytest-playwright."""
    return {**browser_context_args, 'base_url': live_server}


@pytest.fixture(scope='session')
def admin_user(e2e_app) -> User:
    """Usuario admin del seed, aprobado y activo."""
    with e2e_app.app_context():
        user = User.query.filter_by(username=ADMIN_USERNAME).first()
        assert user is not None, 'Seed admin no encontrado — revisar _seed_admin()'
        user.is_approved = True
        user.is_active = True
        db.session.commit()
        return user


@pytest.fixture(autouse=True)
def clear_rate_limits():
    """Limpia el almacén global de rate limit entre casos E2E."""
    rl.clear_rate_limits()
    yield
    rl.clear_rate_limits()


@pytest.fixture
def mail_capture(monkeypatch: pytest.MonkeyPatch) -> list[dict]:
    """Captura llamadas a enqueue_message sin enviar SMTP."""
    captured: list[dict] = []

    def fake_enqueue(msg, *, context: str = 'email') -> None:
        captured.append({
            'context': context,
            'recipients': list(getattr(msg, 'recipients', []) or []),
        })

    monkeypatch.setattr('utils.mail.enqueue_message', fake_enqueue)
    return captured


@pytest.fixture
def logged_in_page(page: Page) -> Page:
    """Página con sesión admin tras login UI (CSRF)."""
    page.goto('/auth/login')
    page.locator('#username').fill(ADMIN_USERNAME)
    page.locator('#password').fill(ADMIN_PASSWORD)
    page.get_by_role('button', name='Entrar').click()
    expect(page).to_have_url(re.compile(r'/blog'))
    return page
