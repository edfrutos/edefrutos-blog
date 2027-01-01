"""UI-02: auth templates use CSS classes, no inline styles or decorative emojis."""

from __future__ import annotations

import pytest

from models import db
from models.user import User
from tests.conftest import ADMIN_USERNAME

AUTH_PATHS = [
    '/auth/login',
    '/auth/register',
    '/auth/forgot-password',
    '/auth/pending',
]

DECORATIVE_EMOJIS = ('👁', '🙈', '⏳')


@pytest.mark.parametrize('path', AUTH_PATHS)
def test_auth_pages_have_no_inline_styles(app, path: str) -> None:
    app.config['REGISTRATION_ENABLED'] = True
    client = app.test_client()
    response = client.get(path)
    assert response.status_code == 200
    html = response.data.decode()
    assert 'style=' not in html
    assert 'auth-panel' in html
    for emoji in DECORATIVE_EMOJIS:
        assert emoji not in html


def test_reset_password_page_has_no_inline_styles(app, admin_user: int) -> None:
    with app.app_context():
        user = db.session.get(User, admin_user)
        assert user is not None
        token = user.generate_reset_token()
        db.session.commit()

    client = app.test_client()
    response = client.get(f'/auth/reset-password/{token}')
    assert response.status_code == 200
    html = response.data.decode()
    assert 'style=' not in html
    assert 'auth-panel' in html
    assert 'password-toggle' in html
    for emoji in DECORATIVE_EMOJIS:
        assert emoji not in html


def test_login_page_uses_auth_panel_classes(app) -> None:
    client = app.test_client()
    response = client.get('/auth/login')
    html = response.data.decode()
    assert 'auth-panel__title' in html
    assert 'Entrar' in html
    assert 'autocomplete="username"' in html
    assert 'autocomplete="current-password"' in html
