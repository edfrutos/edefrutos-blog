"""UI-06: admin users templates use CSS classes, no inline styles."""

from __future__ import annotations

from models import db
from models.user import User

DECORATIVE_EMOJIS = ('⚠️', '✏️', '👥', '📅', '🔑', '📝', '💾')


def test_admin_users_has_no_inline_styles(logged_in_client) -> None:
    response = logged_in_client.get('/admin/users')
    assert response.status_code == 200
    html = response.data.decode()
    assert 'style=' not in html
    assert '<style>' not in html
    for emoji in DECORATIVE_EMOJIS:
        assert emoji not in html


def test_admin_users_uses_admin_layout(logged_in_client) -> None:
    response = logged_in_client.get('/admin/users')
    html = response.data.decode()
    assert response.status_code == 200
    assert 'admin-users-filters' in html
    assert 'admin-table' in html
    assert 'Usuarios' in html
    assert 'Volver al panel' in html
    assert 'scope="col"' in html


def test_admin_user_edit_has_no_inline_styles(logged_in_client, admin_user) -> None:
    response = logged_in_client.get(f'/admin/users/{admin_user}/edit')
    assert response.status_code == 200
    html = response.data.decode()
    assert 'style=' not in html
    assert '<style>' not in html
    for emoji in DECORATIVE_EMOJIS:
        assert emoji not in html


def test_admin_user_edit_uses_profile_layout(logged_in_client, admin_user) -> None:
    response = logged_in_client.get(f'/admin/users/{admin_user}/edit')
    html = response.data.decode()
    assert response.status_code == 200
    assert 'profile-layout' in html
    assert 'admin-user-sidebar' in html
    assert 'Editar usuario' in html
    assert 'Guardar cambios' in html
    assert 'form-check-list' in html


def test_admin_users_requires_admin(app) -> None:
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

    response = client.get('/admin/users')
    assert response.status_code == 403


def test_admin_users_filter_pending(logged_in_client, app) -> None:
    with app.app_context():
        pending = User.create_user(
            username='pendinguser',
            email='pending@example.com',
            password='SecurePass123!',
            is_admin=False,
            is_approved=False,
            is_active=True,
        )
        db.session.add(pending)
        db.session.commit()

    response = logged_in_client.get('/admin/users?filter=pending')
    assert response.status_code == 200
    html = response.data.decode()
    assert 'Pendientes' in html
    assert 'pendinguser' in html
