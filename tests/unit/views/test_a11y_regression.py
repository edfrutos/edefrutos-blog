"""A11Y-01: regresión HTML cross-superficies v2.0."""

from __future__ import annotations

from models import db
from models.post import Post


def test_base_has_skip_link_and_main(app, admin_user, db_session) -> None:
    client = app.test_client()
    response = client.get('/blog')
    html = response.data.decode()

    assert response.status_code == 200
    assert 'class="skip-link" href="#main-content"' in html
    assert 'id="main-content"' in html
    assert '<main id="main-content"' in html


def test_base_nav_has_aria_label(app, admin_user, db_session) -> None:
    client = app.test_client()
    html = client.get('/blog').data.decode()

    assert '<nav aria-label="Principal">' in html


def test_base_footer_contentinfo(app, admin_user, db_session) -> None:
    client = app.test_client()
    html = client.get('/blog').data.decode()

    assert '<footer role="contentinfo">' in html


def test_contact_honeypot_visually_hidden(app, admin_user, db_session) -> None:
    client = app.test_client()
    response = client.get('/contacto')
    html = response.data.decode()

    assert response.status_code == 200
    assert 'visually-hidden' in html
    assert 'aria-hidden="true"' in html


def test_export_blocked_submit_aria_describedby(
    logged_in_client, app, admin_user
) -> None:
    with app.app_context():
        Post.query.delete()
        db.session.commit()

    response = logged_in_client.get('/admin/export')
    html = response.data.decode()

    assert response.status_code == 200
    assert 'id="export-empty-warning"' in html
    assert 'aria-describedby="export-empty-warning"' in html
    assert 'data-export-blocked="true"' in html
