"""Fixtures E2E — app testing, servidor local efímero y base_url para Playwright."""

from __future__ import annotations

import threading
from collections.abc import Generator

import pytest
from werkzeug.serving import make_server

from app import create_app
from models import db
from models.user import User

pytestmark = pytest.mark.e2e

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'  # _seed_admin() en app.py


@pytest.fixture(scope='session')
def e2e_app():
    """App Flask con TestingConfig (SQLite en memoria, CSRF desactivado)."""
    application = create_app('testing')
    yield application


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
    """Usuario admin del seed, aprobado y activo (para fases E2E posteriores)."""
    with e2e_app.app_context():
        user = User.query.filter_by(username=ADMIN_USERNAME).first()
        assert user is not None, 'Seed admin no encontrado — revisar _seed_admin()'
        user.is_approved = True
        user.is_active = True
        db.session.commit()
        return user
