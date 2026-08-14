"""Tests de app._seed_admin — 'admin123' solo en dev/testing, nunca en producción."""

from __future__ import annotations

from app import _seed_admin
from models import db
from models.user import User


def _delete_admin() -> None:
    User.query.filter_by(username='admin').delete()
    db.session.commit()


def test_seed_admin_dev_uses_admin123(app, db_session):
    with app.app_context():
        _delete_admin()
        app.debug = True
        _seed_admin(app)

        admin = User.query.filter_by(username='admin').first()
        assert admin is not None
        assert admin.check_password('admin123')


def test_seed_admin_production_without_env_var_generates_random_password(
    app, db_session, monkeypatch
):
    with app.app_context():
        _delete_admin()
        monkeypatch.setattr(app, 'debug', False)
        monkeypatch.delenv('ADMIN_SEED_PASSWORD', raising=False)
        monkeypatch.setattr('app.secrets.token_urlsafe', lambda n: 'known-random-password')

        _seed_admin(app)

        admin = User.query.filter_by(username='admin').first()
        assert admin is not None
        assert not admin.check_password('admin123')
        assert admin.check_password('known-random-password')


def test_seed_admin_production_respects_env_var(app, db_session, monkeypatch):
    with app.app_context():
        _delete_admin()
        monkeypatch.setattr(app, 'debug', False)
        monkeypatch.setenv('ADMIN_SEED_PASSWORD', 'my-custom-secure-password')

        _seed_admin(app)

        admin = User.query.filter_by(username='admin').first()
        assert admin is not None
        assert admin.check_password('my-custom-secure-password')
        assert not admin.check_password('admin123')

        _delete_admin()
        app.debug = True
        _seed_admin(app)
