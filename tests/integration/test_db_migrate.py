"""Integración: migraciones Alembic y arranque de schema."""

from __future__ import annotations

import sqlite3

import pytest
from flask import Flask
from flask_migrate import upgrade

from app import _init_database, create_app
from config.config import DevelopmentConfig
from models import db, init_db
from models.user import User

OLD_DESCRIPTION = "Artículos, tutoriales y notas sobre desarrollo, sistemas y tecnología."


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


def _post_columns(db_file) -> set[str]:
    conn = sqlite3.connect(db_file)
    columns = {row[1] for row in conn.execute("PRAGMA table_info(posts)").fetchall()}
    conn.close()
    return columns


def test_ai_assistance_migration_up_and_down(tmp_path):
    """g44aiassist01 añade posts.ai_assistance y su downgrade la elimina (GEN-04)."""
    from flask_migrate import downgrade

    db_file = tmp_path / "ai_assistance.db"
    app = Flask(__name__)
    app.config.from_object(DevelopmentConfig)
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_file.as_posix()}"
    init_db(app)

    with app.app_context():
        upgrade()
        assert "ai_assistance" in _post_columns(db_file)
        downgrade(revision="f20baseline001")
        assert "ai_assistance" not in _post_columns(db_file)
        upgrade()
        assert "ai_assistance" in _post_columns(db_file)


def test_upgrade_keeps_werkzeug_info_logs(tmp_path):
    """La config de logs de Alembic no silencia 'Running on ...' de flask run."""
    import logging

    app = Flask(__name__)
    app.config.from_object(DevelopmentConfig)
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{(tmp_path / 'log.db').as_posix()}"
    init_db(app)
    with app.app_context():
        upgrade()

    werkzeug_logger = logging.getLogger("werkzeug")
    assert werkzeug_logger.isEnabledFor(logging.INFO)
    assert not werkzeug_logger.disabled


def test_upgrade_after_setup_logging_keeps_info_events(tmp_path, capsys):
    """create_app() configura los logs y luego migra: los INFO (ai.call…) siguen saliendo."""
    import logging

    import structlog

    from utils.logging_config import setup_logging

    app = Flask(__name__)
    app.config.from_object(DevelopmentConfig)
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{(tmp_path / 'info.db').as_posix()}"
    setup_logging(app)
    init_db(app)
    with app.app_context():
        upgrade()

    structlog.get_logger("ai").info("ai.call", outcome="ok")

    assert "ai.call" in capsys.readouterr().out
    assert logging.getLogger("werkzeug").isEnabledFor(logging.INFO)
    assert not logging.getLogger("sqlalchemy.engine").isEnabledFor(logging.INFO)


def _tables(db_file) -> set[str]:
    conn = sqlite3.connect(db_file)
    names = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    conn.close()
    return names


def test_destinations_migration_up_and_down(tmp_path):
    """h46destinations01 crea la tabla destinations y su downgrade la elimina (DEST-01)."""
    from flask_migrate import downgrade

    db_file = tmp_path / "destinations.db"
    app = Flask(__name__)
    app.config.from_object(DevelopmentConfig)
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_file.as_posix()}"
    init_db(app)

    with app.app_context():
        upgrade()
        assert "destinations" in _tables(db_file)
        conn = sqlite3.connect(db_file)
        columns = {row[1] for row in conn.execute("PRAGMA table_info(destinations)").fetchall()}
        conn.close()
        assert {"credential_encrypted", "default_status", "ai_provider", "ai_model", "last_check_code"} <= columns
        downgrade(revision="g44aiassist01")
        assert "destinations" not in _tables(db_file)
        upgrade()
        assert "destinations" in _tables(db_file)


def test_post_sends_migration_up_and_down(tmp_path):
    """i47postsends01 crea post_sends y su downgrade la elimina (SEND-03)."""
    from flask_migrate import downgrade

    db_file = tmp_path / "post_sends.db"
    app = Flask(__name__)
    app.config.from_object(DevelopmentConfig)
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_file.as_posix()}"
    init_db(app)

    with app.app_context():
        upgrade()
        assert "post_sends" in _tables(db_file)
        downgrade(revision="h46destinations01")
        assert "post_sends" not in _tables(db_file)
        assert "destinations" in _tables(db_file)
        upgrade()
        assert "post_sends" in _tables(db_file)


def test_site_settings_migration_upgrade_and_downgrade(tmp_path):
    """j49sitesettings01 crea site_settings sin filas y su downgrade la elimina."""
    from flask_migrate import downgrade

    db_file = tmp_path / "settings.db"
    app = Flask(__name__)
    app.config.from_object(DevelopmentConfig)
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_file.as_posix()}"
    init_db(app)

    def tables() -> set[str]:
        conn = sqlite3.connect(db_file)
        names = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        conn.close()
        return names

    with app.app_context():
        upgrade()
        assert "site_settings" in tables()
        assert db.session.execute(db.text("SELECT COUNT(*) FROM site_settings")).scalar() == 0
        db.session.remove()
        downgrade(revision="i47postsends01")
        assert "site_settings" not in tables()
        assert "post_sends" in tables()


def test_send_sync_migration_keeps_existing_rows(tmp_path):
    """k51sendsync01 añade sus columnas sin perder destinos ni envíos, y se puede deshacer."""
    from flask_migrate import downgrade

    db_file = tmp_path / "sync.db"
    app = Flask(__name__)
    app.config.from_object(DevelopmentConfig)
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_file.as_posix()}"
    init_db(app)

    def query(sql: str) -> list[tuple]:
        conn = sqlite3.connect(db_file)
        rows = conn.execute(sql).fetchall()
        conn.commit()
        conn.close()
        return rows

    with app.app_context():
        upgrade(revision="j49sitesettings01")
        query(
            "INSERT INTO destinations (id, name, base_url, kind, username, credential_encrypted, default_status,"
            " is_active, created_at, updated_at) VALUES (1, 'WP', 'https://wp.example.com', 'wordpress', 'e', 'x',"
            " 'draft', 1, '2026-12-01', '2026-12-01')"
        )
        query(
            "INSERT INTO post_sends (id, post_id, destination_id, status, code, message, remote_id, created_at)"
            " VALUES (1, 1, 1, 'ok', 'ok', '', 42, '2026-12-01')"
        )
        upgrade()
        assert query("SELECT name, omit_repeated_image FROM destinations") == [("WP", 1)]
        assert query("SELECT remote_id, content_hash FROM post_sends") == [(42, None)]
        db.session.remove()
        downgrade(revision="j49sitesettings01")
        assert query("SELECT name FROM destinations") == [("WP",)]
        assert query("SELECT remote_id FROM post_sends") == [(42,)]
        assert "omit_repeated_image" not in {row[1] for row in query("PRAGMA table_info(destinations)")}


@pytest.mark.parametrize(
    ("has_user", "saved", "expected"),
    [
        (False, None, []),
        (True, None, [("EdeFrutos Blog", OLD_DESCRIPTION, None)]),
        (True, ("Mi blog", None, "Hola"), [("Mi blog", OLD_DESCRIPTION, "Hola")]),
        (True, (None, "La mía", None), [("EdeFrutos Blog", "La mía", None)]),
    ],
)
def test_publicablog_migration_keeps_texts_of_existing_blogs(tmp_path, has_user, saved, expected):
    """l52publicablog01 guarda los textos de siempre solo si el blog ya estaba en uso."""
    from flask_migrate import downgrade

    db_file = tmp_path / "rename.db"
    app = Flask(__name__)
    app.config.from_object(DevelopmentConfig)
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_file.as_posix()}"
    init_db(app)

    def query(sql: str, params: tuple = ()) -> list[tuple]:
        conn = sqlite3.connect(db_file)
        rows = conn.execute(sql, params).fetchall()
        conn.commit()
        conn.close()
        return rows

    texts = "SELECT name, description, intro FROM site_settings"
    with app.app_context():
        upgrade(revision="k51sendsync01")
        if has_user:
            query(
                "INSERT INTO users (username, email, password_hash, created_at, updated_at)"
                " VALUES ('ana', 'ana@example.com', 'x', '2026-12-01', '2026-12-01')"
            )
        if saved:
            query(
                "INSERT INTO site_settings (id, name, description, intro, updated_at)"
                " VALUES (1, ?, ?, ?, '2026-12-01')",
                saved,
            )
        upgrade()
        assert query(texts) == expected
        downgrade(revision="k51sendsync01")
        assert query(texts) == expected
