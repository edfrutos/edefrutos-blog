"""UI-04: admin dashboard template uses CSS classes, no inline styles."""

from __future__ import annotations

from models import db
from models.post import Post
from models.user import User

DECORATIVE_EMOJIS = ('⬇', '📝')


def _seed_post(app, admin_user) -> None:
    with app.app_context():
        post = Post(
            title='Dashboard test post',
            content='Contenido de prueba.',
            slug='dashboard-test-post',
            user_id=admin_user,
        )
        post.publish()
        db.session.add(post)
        db.session.commit()


def test_admin_dashboard_has_no_inline_styles(logged_in_client, app, admin_user) -> None:
    _seed_post(app, admin_user)
    response = logged_in_client.get('/admin/')
    assert response.status_code == 200
    html = response.data.decode()
    assert 'style=' not in html
    assert '<style>' not in html
    for emoji in DECORATIVE_EMOJIS:
        assert emoji not in html


def test_admin_dashboard_uses_admin_layout(logged_in_client, app, admin_user) -> None:
    _seed_post(app, admin_user)
    response = logged_in_client.get('/admin/')
    html = response.data.decode()
    assert response.status_code == 200
    assert 'admin-stats' in html
    assert 'admin-quick-actions' in html
    assert 'admin-table' in html
    assert 'Panel de administración' in html
    assert 'Exportar WordPress' in html
    assert 'Total posts' in html
    assert 'Usuarios pendientes' in html


def test_admin_dashboard_requires_admin(app) -> None:
    client = app.test_client()
    with app.app_context():
        user = User.create_user(
            username='regular',
            email='regular@example.com',
            password='SecurePass123!',
            is_admin=False,
            is_approved=True,
            is_active=True,
        )
        db.session.add(user)
        db.session.commit()

    login = client.post(
        '/auth/login',
        data={'username': 'regular', 'password': 'SecurePass123!'},
    )
    assert login.status_code == 302

    response = client.get('/admin/')
    assert response.status_code == 403
