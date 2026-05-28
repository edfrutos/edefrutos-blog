"""UI-03: profile template uses CSS classes, no inline styles."""

from __future__ import annotations

DECORATIVE_EMOJIS = ('👤', '📷', '🗑', '💾')


def test_profile_page_has_no_inline_styles(logged_in_client) -> None:
    response = logged_in_client.get('/auth/profile')
    assert response.status_code == 200
    html = response.data.decode()
    assert 'style=' not in html
    assert '<style>' not in html
    for emoji in DECORATIVE_EMOJIS:
        assert emoji not in html


def test_profile_page_uses_profile_layout(logged_in_client) -> None:
    response = logged_in_client.get('/auth/profile')
    html = response.data.decode()
    assert 'profile-layout' in html
    assert 'admin-page-header' in html
    assert 'Guardar cambios' in html
    assert 'password-field' in html
    assert 'Mi perfil' in html


def test_profile_requires_login(app) -> None:
    client = app.test_client()
    response = client.get('/auth/profile')
    assert response.status_code == 302
