"""Integración: un visitante sin sesión no puede abrir la vista previa de un borrador."""

from __future__ import annotations

from app import create_app
from models import db
from models.post import Post
from models.user import User


def test_anonymous_visitor_is_sent_to_login():
    app = create_app('testing')
    with app.app_context():
        admin = User.query.filter_by(is_admin=True).first()
        post = Post(title='Borrador privado', content='Nadie debe verlo', slug='borrador-privado-anon',
                    user_id=admin.id)
        db.session.add(post)
        db.session.commit()
        post_id = post.id

    response = app.test_client().get(f'/admin/post/{post_id}/preview')

    assert response.status_code == 302
    assert '/auth/login' in response.headers['Location']
    assert 'Nadie debe verlo' not in response.get_data(as_text=True)
