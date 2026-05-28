"""UI-01: login template uses CSS classes, no inline styles."""


def test_login_page_has_no_inline_styles(app):
    client = app.test_client()
    response = client.get('/auth/login')
    assert response.status_code == 200
    html = response.data.decode()
    assert 'style=' not in html


def test_login_page_uses_auth_panel_classes(app):
    client = app.test_client()
    response = client.get('/auth/login')
    html = response.data.decode()
    assert 'auth-panel' in html
    assert 'auth-panel__title' in html
    assert 'Entrar' in html
