"""Publicación programada: la entrada se publica sola a su hora y nunca antes."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta

import pytest
from flask import Flask
from sqlalchemy.exc import OperationalError

from models import db
from models.post import Post
from models.user import User
from utils import scheduling
from utils.date_helpers import input_datetime
from utils.scheduling import ScheduleError, parse_schedule, utc_now


def _scheduled(app, title: str, when: datetime) -> tuple[int, str]:
    with app.app_context():
        admin = User.query.filter_by(is_admin=True).first()
        post = Post(title=title, content='Texto', slug=Post.create_slug(title), user_id=admin.id, tags='programada')
        post.scheduled_at = when
        db.session.add(post)
        db.session.commit()
        return post.id, post.slug


def _get(app, post_id: int) -> Post:
    with app.app_context():
        db.session.expire_all()
        post = db.session.get(Post, post_id)
        assert post is not None
        return post


def _by_title(app, title: str) -> Post:
    with app.app_context():
        db.session.expire_all()
        return Post.query.filter_by(title=title).one()


def _form(title: str, action: str, scheduled_at: str = '') -> dict[str, str]:
    return {'title': title, 'content': 'Texto', 'action': action, 'scheduled_at': scheduled_at}


def _tomorrow() -> datetime:
    return (utc_now() + timedelta(days=1)).replace(second=0, microsecond=0)


# ── Visibilidad ──────────────────────────────────────────────────────────────

def test_hidden_everywhere_until_its_time(app, logged_in_client):
    _, slug = _scheduled(app, 'Entrada del futuro', utc_now() + timedelta(hours=1))
    anon = app.test_client()

    assert anon.get(f'/post/{slug}').status_code == 404
    assert anon.get(f'/api/posts/{slug}').status_code == 404
    for url in ('/blog', '/feed.xml', '/sitemap.xml', '/api/posts', '/buscar?q=futuro'):
        assert slug not in anon.get(url).data.decode(), url


def test_published_by_the_first_visit_with_the_chosen_date(app):
    when = utc_now().replace(microsecond=0) - timedelta(minutes=5)
    post_id, slug = _scheduled(app, 'Entrada que ya toca', when)

    assert app.test_client().get(f'/post/{slug}').status_code == 200
    post = _get(app, post_id)
    assert post.is_published and post.scheduled_at is None
    assert post.published_at == when and post.updated_at == when


def test_health_check_also_publishes_but_static_files_do_not(app):
    post_id, _ = _scheduled(app, 'Sin visitas', utc_now() - timedelta(seconds=1))
    client = app.test_client()
    client.get('/static/css/app.css')
    assert not _get(app, post_id).is_published
    client.get('/health')
    assert _get(app, post_id).is_published


def test_database_error_does_not_break_the_page(app, monkeypatch):
    def fail() -> int:
        raise OperationalError('UPDATE posts', {}, Exception('database is locked'))

    monkeypatch.setattr(scheduling, 'publish_due_posts', fail)
    assert app.test_client().get('/blog').status_code == 200


# ── Editor y panel ───────────────────────────────────────────────────────────

def test_schedule_a_new_post_and_change_it(app, logged_in_client):
    when = _tomorrow()
    page = logged_in_client.post(
        '/admin/post/new', data=_form('Nueva programada', 'schedule', input_datetime(when)), follow_redirects=True,
    ).data.decode()
    post = _by_title(app, 'Nueva programada')
    assert post.scheduled_at == when and not post.is_published and post.published_at is None
    assert 'programado para el' in page and 'Programado</span>' in page and 'Publicar ahora' in page

    form = logged_in_client.get(f'/admin/post/{post.id}/edit').data.decode()
    assert f'value="{input_datetime(when)}"' in form
    assert 'Quitar programación y guardar borrador' in form
    assert 'Programada: aún no publicada' in logged_in_client.get(f'/admin/post/{post.id}/preview').data.decode()

    later = when + timedelta(days=2)
    logged_in_client.post(f'/admin/post/{post.id}/edit',
                          data=_form('Nueva programada', 'schedule', input_datetime(later)))
    assert _get(app, post.id).scheduled_at == later


@pytest.mark.parametrize('raw', ['', 'mañana', '2020-01-01T10:00', '0001-01-01T00:00'])
def test_bad_date_never_loses_the_text(app, logged_in_client, raw):
    title = f'Fecha mala «{raw}»'
    page = logged_in_client.post(
        '/admin/post/new', data=_form(title, 'schedule', raw), follow_redirects=True,
    ).data.decode()
    post = _by_title(app, title)
    assert post.scheduled_at is None and not post.is_published
    assert 'Se ha guardado como borrador, sin programar.' in page


def test_bad_date_keeps_the_previous_schedule(app, logged_in_client):
    when = _tomorrow()
    post_id, _ = _scheduled(app, 'Sigue programada', when)
    page = logged_in_client.post(f'/admin/post/{post_id}/edit', data=_form('Título nuevo', 'schedule', 'x'),
                                 follow_redirects=True).data.decode()
    post = _get(app, post_id)
    assert (post.title, post.scheduled_at) == ('Título nuevo', when)
    assert 'Sigue programada para el' in page


@pytest.mark.parametrize(('action', 'published', 'kept'),
                         [('draft', False, False), ('publish', True, False), ('preview', False, True)])
def test_other_buttons_on_a_scheduled_post(app, logged_in_client, action, published, kept):
    when = _tomorrow()
    post_id, _ = _scheduled(app, f'Botón {action}', when)
    logged_in_client.post(f'/admin/post/{post_id}/edit', data=_form(f'Botón {action}', action, input_datetime(when)))
    post = _get(app, post_id)
    assert post.is_published is published
    assert post.scheduled_at == (when if kept else None)


def test_publish_now_from_the_panel_clears_the_schedule(app, logged_in_client):
    post_id, _ = _scheduled(app, 'Con prisa', _tomorrow())
    logged_in_client.post(f'/admin/post/{post_id}/toggle')
    post = _get(app, post_id)
    assert post.is_published and post.scheduled_at is None


def test_saving_after_it_was_published_meanwhile_keeps_it_published(app, logged_in_client):
    post_id, _ = _scheduled(app, 'Se adelantó', utc_now() - timedelta(minutes=1))
    logged_in_client.post(f'/admin/post/{post_id}/edit',
                          data=_form('Se adelantó, corregida', 'schedule', '2020-01-01T10:00'))
    post = _get(app, post_id)
    assert post.is_published and post.title == 'Se adelantó, corregida' and post.scheduled_at is None


# ── Zona horaria ─────────────────────────────────────────────────────────────

@pytest.mark.parametrize(('raw', 'expected'), [
    ('2030-01-15T09:00', datetime(2030, 1, 15, 8, 0)),   # invierno: UTC+1
    ('2030-07-15T09:00', datetime(2030, 7, 15, 7, 0)),   # verano: UTC+2
])
def test_form_time_is_blog_time(app, raw, expected):
    with app.app_context():
        assert parse_schedule(raw) == expected
        assert input_datetime(expected) == raw


def test_other_timezone(app, monkeypatch):
    monkeypatch.setitem(app.config, 'SITE_TIMEZONE', 'America/Mexico_City')
    with app.app_context():
        assert parse_schedule('2030-01-15T09:00') == datetime(2030, 1, 15, 15, 0)
        with pytest.raises(ScheduleError):
            parse_schedule('')


# ── Migración ────────────────────────────────────────────────────────────────

def test_migration_up_and_down_keeps_posts(tmp_path):
    from flask_migrate import downgrade, upgrade

    from config.config import DevelopmentConfig
    from models import init_db

    db_file = tmp_path / 'schedule.db'
    app = Flask(__name__)
    app.config.from_object(DevelopmentConfig)
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_file.as_posix()}'
    init_db(app)

    def query(sql: str) -> list[tuple]:
        conn = sqlite3.connect(db_file)
        rows = conn.execute(sql).fetchall()
        conn.commit()
        conn.close()
        return rows

    with app.app_context():
        upgrade(revision='l52publicablog01')
        query("INSERT INTO users (id, username, email, password_hash, created_at, updated_at)"
              " VALUES (1, 'ana', 'ana@example.com', 'x', '2026-12-01', '2026-12-01')")
        query("INSERT INTO posts (id, title, content, slug, user_id, created_at, updated_at)"
              " VALUES (1, 'Hola', 'Texto', 'hola', 1, '2026-12-01', '2026-12-01')")
        upgrade()
        assert query('SELECT title, scheduled_at FROM posts') == [('Hola', None)]
        query("UPDATE posts SET scheduled_at = '2030-01-01 10:00:00'")
        db.session.remove()
        downgrade(revision='l52publicablog01')
        assert query('SELECT title, is_published FROM posts') == [('Hola', 0)]
        assert 'scheduled_at' not in {row[1] for row in query('PRAGMA table_info(posts)')}
