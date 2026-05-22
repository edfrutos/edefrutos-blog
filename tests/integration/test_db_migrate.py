"""Integración: migraciones Alembic y arranque de schema."""

from __future__ import annotations

import sqlite3

from flask import Flask
from flask_migrate import upgrade

from app import _init_database, create_app
from config.config import DevelopmentConfig
from models import db, init_db
from models.user import User


def test_greenfield_upgrade_creates_users_and_posts(tmp_path):
    """BD vacía + upgrade crea tablas users y posts (INFRA-01b)."""
    db_file = tmp_path / "greenfield.db"
    uri = f"sqlite:///{db_file.as_posix()}"

    app = Flask(__name__)
    app.config.from_object(DevelopmentConfig)
    app.config["SQLALCHEMY_DATABASE_URI"] = uri
    init_db(app)

    with app.app_context():
        upgrade()

    conn = sqlite3.connect(db_file)
    tables = {
        row[0]
        for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
    }
    conn.close()

    assert "users" in tables
    assert "posts" in tables


def test_create_app_testing_still_seeds_admin():
    """TestingConfig sigue con create_all + seed admin (regresión conftest)."""
    app = create_app("testing")
    with app.app_context():
        admin = User.query.filter_by(username="admin").first()
        assert admin is not None
        assert admin.is_admin is True


def test_init_database_uses_upgrade_when_not_testing(tmp_path, monkeypatch):
    """Dev/prod invoca upgrade(), no create_all directo en factory."""
    calls: list[str] = []

    def fake_upgrade() -> None:
        calls.append("upgrade")

    def fake_create_all() -> None:
        calls.append("create_all")

    monkeypatch.setattr(db, "create_all", fake_create_all)

    app = Flask(__name__)
    app.config.from_object(DevelopmentConfig)
    app.config["TESTING"] = False
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{tmp_path / 'dev.db'}"
    app.testing = False

    import flask_migrate

    monkeypatch.setattr(flask_migrate, "upgrade", fake_upgrade)

    with app.app_context():
        _init_database(app)

    assert calls == ["upgrade"]
