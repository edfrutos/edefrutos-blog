"""Fixtures pytest compartidas — create_app('testing'), admin seed, cleanup uploads."""

from __future__ import annotations

import os
from collections.abc import Generator

import pytest

from app import create_app
from models import db
from models.user import User

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'  # _seed_admin() en app.py
AVATARS_DIR = 'static/uploads/avatars'


def _clean_avatars_dir() -> None:
    """Elimina avatars de ejecuciones pytest preservando .gitkeep."""
    if not os.path.exists(AVATARS_DIR):
        return
    for name in os.listdir(AVATARS_DIR):
        if name != '.gitkeep':
            os.remove(os.path.join(AVATARS_DIR, name))


@pytest.fixture(scope='module')
def app():
    """App Flask con TestingConfig (SQLite en memoria, CSRF desactivado)."""
    application = create_app('testing')
    yield application


@pytest.fixture(scope='module')
def client(app):
    """Cliente de pruebas Werkzeug."""
    return app.test_client()


@pytest.fixture(scope='module')
def db_session(app) -> Generator:
    """Sesión SQLAlchemy dentro del contexto de la app."""
    with app.app_context():
        yield db


@pytest.fixture(scope='module')
def admin_user(app, db_session) -> User:
    """Usuario admin del seed, aprobado y activo."""
    with app.app_context():
        user = User.query.filter_by(username=ADMIN_USERNAME).first()
        assert user is not None, 'Seed admin no encontrado — revisar _seed_admin()'
        user.is_approved = True
        user.is_active = True
        db.session.commit()
        return user


@pytest.fixture(scope='module')
def logged_in_client(client, admin_user):
    """Cliente con sesión admin (POST login → 302, cookie establecida)."""
    response = client.post(
        '/auth/login',
        data={'username': ADMIN_USERNAME, 'password': ADMIN_PASSWORD},
    )
    assert response.status_code == 302, f'Login falló: {response.status_code}'
    return client


@pytest.fixture(scope='module', autouse=True)
def clean_avatar_uploads():
    """Limpia avatars antes y después de la batería de integración HTTP."""
    _clean_avatars_dir()
    yield
    _clean_avatars_dir()
