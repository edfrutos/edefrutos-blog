"""Tests de app._seed_admin — 'admin123' solo con dev/testing explícito, nunca por defecto."""

from __future__ import annotations

from collections.abc import Iterator

import pytest

from app import _admin_seed_allows_default_password, _seed_admin
from models import db
from models.user import User


def _delete_admin() -> None:
    User.query.filter_by(username='admin').delete()
    db.session.commit()


@pytest.fixture
def no_admin(app, db_session) -> Iterator[None]:
    """Borra el admin antes del test y lo vuelve a sembrar con 'admin123' al acabar."""
    with app.app_context():
        _delete_admin()
        yield
        _delete_admin()
        with pytest.MonkeyPatch.context() as mp:
            mp.setitem(app.config, 'ADMIN_SEED_ALLOW_DEFAULT_PASSWORD', True)
            mp.delenv('ADMIN_SEED_PASSWORD', raising=False)
            _seed_admin(app)


# ── Cuándo se permite 'admin123' ─────────────────────────────────────────────

@pytest.mark.parametrize('config_name', ['development', 'testing'])
def test_explicit_dev_or_testing_allows_default_password(config_name, monkeypatch):
    monkeypatch.delenv('FLASK_ENV', raising=False)
    assert _admin_seed_allows_default_password(config_name) is True


def test_production_disallows_default_password(monkeypatch):
    monkeypatch.setenv('FLASK_ENV', 'development')
    assert _admin_seed_allows_default_password('production') is False


def test_without_flask_env_disallows_default_password(monkeypatch):
    """Caso Docker sin .env: FLASK_ENV ausente no debe habilitar 'admin123'."""
    monkeypatch.delenv('FLASK_ENV', raising=False)
    assert _admin_seed_allows_default_password(None) is False


@pytest.mark.parametrize('flask_env', ['development', 'testing'])
def test_flask_env_dev_or_testing_allows_default_password(flask_env, monkeypatch):
    monkeypatch.setenv('FLASK_ENV', flask_env)
    assert _admin_seed_allows_default_password(None) is True


@pytest.mark.parametrize('flask_env', ['production', 'staging', ''])
def test_other_flask_env_disallows_default_password(flask_env, monkeypatch):
    monkeypatch.setenv('FLASK_ENV', flask_env)
    assert _admin_seed_allows_default_password(None) is False


def test_testing_app_fixture_allows_default_password(app):
    """create_app('testing') expone la decisión en la config."""
    assert app.config['ADMIN_SEED_ALLOW_DEFAULT_PASSWORD'] is True


# ── _seed_admin ──────────────────────────────────────────────────────────────

def test_seed_admin_dev_uses_admin123(app, no_admin, monkeypatch):
    monkeypatch.setitem(app.config, 'ADMIN_SEED_ALLOW_DEFAULT_PASSWORD', True)
    monkeypatch.delenv('ADMIN_SEED_PASSWORD', raising=False)

    _seed_admin(app)

    admin = User.query.filter_by(username='admin').first()
    assert admin is not None
    assert admin.check_password('admin123')


def test_seed_admin_not_allowed_without_env_var_skips_admin(app, no_admin, monkeypatch):
    """Sin ADMIN_SEED_PASSWORD fuera de dev/testing no se crea admin ni se genera contraseña."""
    monkeypatch.setitem(app.config, 'ADMIN_SEED_ALLOW_DEFAULT_PASSWORD', False)
    monkeypatch.delenv('ADMIN_SEED_PASSWORD', raising=False)

    _seed_admin(app)

    assert User.query.filter_by(username='admin').first() is None


def test_seed_admin_not_allowed_respects_env_var(app, no_admin, monkeypatch):
    monkeypatch.setitem(app.config, 'ADMIN_SEED_ALLOW_DEFAULT_PASSWORD', False)
    monkeypatch.setenv('ADMIN_SEED_PASSWORD', 'my-custom-secure-password')

    _seed_admin(app)

    admin = User.query.filter_by(username='admin').first()
    assert admin is not None
    assert admin.check_password('my-custom-secure-password')
    assert not admin.check_password('admin123')


def test_seed_admin_tolerates_concurrent_creation(app, no_admin, monkeypatch):
    """Dos workers sin --preload: el segundo no ve el admin y su INSERT choca con el primero."""
    monkeypatch.setitem(app.config, 'ADMIN_SEED_ALLOW_DEFAULT_PASSWORD', True)
    monkeypatch.delenv('ADMIN_SEED_PASSWORD', raising=False)
    _seed_admin(app)
    monkeypatch.setattr('app._admin_exists', lambda: False)

    _seed_admin(app)  # no debe lanzar IntegrityError

    assert User.query.filter_by(username='admin').count() == 1
