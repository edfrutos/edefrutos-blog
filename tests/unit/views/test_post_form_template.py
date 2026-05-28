"""UI-05: post form template uses CSS classes, no inline styles."""

from __future__ import annotations

from models import db
from models.post import Post
from models.user import User

DECORATIVE_EMOJIS = ('💾', '🚀', '📤', '🖼', '📐', '⬜', '🎯', '⬅', '➡', '↔')


def _seed_post(app, admin_user) -> int:
    with app.app_context():
        post = Post(
            title='Post form test',
            content='Contenido de prueba.',
            slug='post-form-test',
            user_id=admin_user,
        )
        post.publish()
        db.session.add(post)
        db.session.commit()
        return post.id


def test_post_form_new_has_no_inline_styles(logged_in_client) -> None:
    response = logged_in_client.get('/admin/post/new')
    assert response.status_code == 200
    html = response.data.decode()
    assert 'style=' not in html
    assert '<style>' not in html
    for emoji in DECORATIVE_EMOJIS:
        assert emoji not in html


def test_post_form_new_uses_post_form_layout(logged_in_client) -> None:
    response = logged_in_client.get('/admin/post/new')
    html = response.data.decode()
    assert response.status_code == 200
    assert 'post-form' in html
    assert 'admin-page-header' in html
    assert 'img-pos-modal' in html
    assert 'Guardar borrador' in html
    assert 'Nuevo post' in html


def test_post_form_edit_uses_edit_title(logged_in_client, app, admin_user) -> None:
    post_id = _seed_post(app, admin_user)
    response = logged_in_client.get(f'/admin/post/{post_id}/edit')
    assert response.status_code == 200
    assert 'Editar post' in response.data.decode()


def test_post_form_requires_admin(app) -> None:
    client = app.test_client()
    with app.app_context():
        user = User.create_user(
            username='regular2',
            email='regular2@example.com',
            password='SecurePass123!',
            is_admin=False,
            is_approved=True,
            is_active=True,
        )
        db.session.add(user)
        db.session.commit()

    login = client.post(
        '/auth/login',
        data={'username': 'regular2', 'password': 'SecurePass123!'},
    )
    assert login.status_code == 302

    response = client.get('/admin/post/new')
    assert response.status_code == 403
