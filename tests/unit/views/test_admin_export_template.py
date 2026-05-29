"""UI-07: admin export template uses CSS classes, no inline styles."""

from __future__ import annotations

from models import db
from models.post import Post
from models.user import User

DECORATIVE_EMOJIS = ('⬇', '⚠️', '⚠')


def _seed_post(app, admin_user) -> None:
    with app.app_context():
        post = Post(
            title='Export test post',
            content='Contenido de prueba.',
            slug='export-test-post',
            user_id=admin_user,
        )
        post.publish()
        db.session.add(post)
        db.session.commit()


def test_admin_export_has_no_inline_styles(logged_in_client, app, admin_user) -> None:
    _seed_post(app, admin_user)
    response = logged_in_client.get('/admin/export')
    assert response.status_code == 200
    html = response.data.decode()
    assert 'style=' not in html
    assert '<style>' not in html
    for emoji in DECORATIVE_EMOJIS:
        assert emoji not in html


def test_admin_export_uses_admin_layout(logged_in_client, app, admin_user) -> None:
    _seed_post(app, admin_user)
    response = logged_in_client.get('/admin/export')
    html = response.data.decode()
    assert response.status_code == 200
    assert 'admin-stats' in html
    assert 'admin-stats--3' in html
    assert 'Exportar a WordPress' in html
    assert 'Volver al panel' in html
    assert 'export-options' in html
    assert 'Descargar XML para WordPress' in html
    assert 'exportForm' in html


def test_admin_export_requires_admin(app) -> None:
    client = app.test_client()
    with app.app_context():
        user = User.create_user(
            username='regular-export',
            email='regular-export@example.com',
            password='SecurePass123!',
            is_admin=False,
            is_approved=True,
            is_active=True,
        )
        db.session.add(user)
        db.session.commit()

    login = client.post(
        '/auth/login',
        data={'username': 'regular-export', 'password': 'SecurePass123!'},
    )
    assert login.status_code == 302

    response = client.get('/admin/export')
    assert response.status_code == 403


def test_admin_export_includes_external_script(logged_in_client, app, admin_user) -> None:
    _seed_post(app, admin_user)
    response = logged_in_client.get('/admin/export')
    html = response.data.decode()
    assert response.status_code == 200
    assert 'admin-export.js' in html
    assert 'function updatePreview' not in html


def test_admin_export_empty_guard(app, logged_in_client, admin_user) -> None:
    with app.app_context():
        Post.query.delete()
        db.session.commit()

    response = logged_in_client.get('/admin/export')
    html = response.data.decode()
    assert response.status_code == 200
    assert 'admin-export-warning' in html
    assert 'disabled' in html
    assert 'data-export-blocked="true"' in html
