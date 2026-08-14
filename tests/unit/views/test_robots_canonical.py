"""Tests HTTP de robots.txt y canonical tags."""

from __future__ import annotations

from models import db
from models.post import Post


def _published_post(app, admin_user, slug: str = 'canonical-post') -> str:
    with app.app_context():
        post = Post(
            title='Canonical Post',
            content='Contenido.',
            slug=slug,
            user_id=admin_user,
        )
        post.publish()
        db.session.add(post)
        db.session.commit()
        return slug


def test_robots_route_returns_plain_text(app, admin_user, db_session):
    client = app.test_client()
    response = client.get('/robots.txt')

    assert response.status_code == 200
    assert 'text/plain' in response.content_type
    body = response.data.decode()
    assert 'Sitemap: https://test.example.com/sitemap.xml' in body
    assert 'Disallow: /admin/' in body


def test_blog_listing_has_canonical_without_pagination(app, admin_user, db_session):
    _published_post(app, admin_user)
    client = app.test_client()
    response = client.get('/blog?page=2')
    html = response.data.decode()

    assert response.status_code == 200
    assert (
        '<link rel="canonical" href="https://test.example.com/blog">'
        in html
    )
    assert 'page=' not in html.split('rel="canonical"')[1].split('"')[2]


def test_post_detail_has_canonical_link(app, admin_user, db_session):
    slug = _published_post(app, admin_user)
    client = app.test_client()
    response = client.get(f'/post/{slug}')
    html = response.data.decode()

    assert response.status_code == 200
    assert (
        f'<link rel="canonical" href="https://test.example.com/post/{slug}">'
        in html
    )


def test_contact_page_has_canonical_link(app, admin_user, db_session):
    client = app.test_client()
    response = client.get('/contacto')
    html = response.data.decode()

    assert response.status_code == 200
    assert (
        '<link rel="canonical" href="https://test.example.com/contacto">'
        in html
    )


def test_blog_listing_has_self_referencing_hreflang(app, admin_user, db_session):
    _published_post(app, admin_user)
    client = app.test_client()
    response = client.get('/blog?page=2')
    html = response.data.decode()

    assert response.status_code == 200
    assert (
        '<link rel="alternate" hreflang="es-ES" href="https://test.example.com/blog">'
        in html
    )
    assert (
        '<link rel="alternate" hreflang="x-default" href="https://test.example.com/blog">'
        in html
    )


def test_post_detail_has_self_referencing_hreflang(app, admin_user, db_session):
    slug = _published_post(app, admin_user)
    client = app.test_client()
    response = client.get(f'/post/{slug}')
    html = response.data.decode()

    assert response.status_code == 200
    assert (
        f'<link rel="alternate" hreflang="es-ES" href="https://test.example.com/post/{slug}">'
        in html
    )
    assert (
        f'<link rel="alternate" hreflang="x-default" href="https://test.example.com/post/{slug}">'
        in html
    )


def test_contact_page_has_self_referencing_hreflang(app, admin_user, db_session):
    client = app.test_client()
    response = client.get('/contacto')
    html = response.data.decode()

    assert response.status_code == 200
    assert (
        '<link rel="alternate" hreflang="es-ES" href="https://test.example.com/contacto">'
        in html
    )
    assert (
        '<link rel="alternate" hreflang="x-default" href="https://test.example.com/contacto">'
        in html
    )
