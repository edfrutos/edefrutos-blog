"""Factory Flask app contra PostgreSQL (integración opt-in)."""

from __future__ import annotations

from flask import Flask
from flask_migrate import upgrade

from app import _seed_admin, create_app
from models import db


def create_pg_app(database_url: str) -> Flask:
    """App con blueprints completos, schema vía Alembic upgrade y admin seed."""
    app = create_app('testing')

    with app.app_context():
        db.session.remove()
        db.engine.dispose()

    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.testing = False

    with app.app_context():
        upgrade()
        _seed_admin()

    return app
