"""Fixtures pytest function-scoped para tests unitarios (BD aislada por prueba)."""

from __future__ import annotations

from collections.abc import Generator

import pytest

from app import create_app
from models import db
from models.user import User
from tests.conftest import ADMIN_PASSWORD, ADMIN_USERNAME
from utils.image_helpers import avif_codec_available

__all__ = ['ADMIN_PASSWORD', 'ADMIN_USERNAME', 'requires_avif']

requires_avif = pytest.mark.skipif(
    not avif_codec_available(),
    reason='Pillow AVIF codec not available',
)


@pytest.fixture(scope='function')
def app() -> Generator:
    """App Flask aislada por prueba — SQLite en memoria fresco."""
    application = create_app('testing')
    with application.app_context():
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture(scope='function')
def db_session(app) -> Generator:
    """Sesión SQLAlchemy dentro del contexto de la app por prueba."""
    with app.app_context():
        yield db


@pytest.fixture(scope='function')
def admin_user(app, db_session) -> int:
    """ID del admin del seed (evita DetachedInstanceError entre pruebas)."""
    with app.app_context():
        user = User.query.filter_by(username=ADMIN_USERNAME).first()
        assert user is not None, 'Seed admin no encontrado — revisar _seed_admin()'
        user.is_approved = True
        user.is_active = True
        db.session.commit()
        return user.id


@pytest.fixture(scope='function')
def logged_in_client(app, admin_user):
    """Cliente con sesión admin autenticada."""
    client = app.test_client()
    response = client.post(
        '/auth/login',
        data={'username': ADMIN_USERNAME, 'password': ADMIN_PASSWORD},
    )
    assert response.status_code == 302, f'Login falló: {response.status_code}'
    return client
