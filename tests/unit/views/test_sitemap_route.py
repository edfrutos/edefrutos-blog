"""Tests HTTP de la ruta /sitemap.xml."""

from __future__ import annotations

from xml.etree import ElementTree as ET

from models import db
from models.post import Post


def _published_post(app, admin_user, slug: str = 'route-sitemap-post') -> str:
    with app.app_context():
        post = Post(
            title='Sitemap Route',
            content='Contenido.',
            slug=slug,
            user_id=admin_user,
        )
        post.publish()
        db.session.add(post)
        db.session.commit()
        return slug


def test_sitemap_route_returns_xml(app, admin_user, db_session):
    client = app.test_client()
    response = client.get('/sitemap.xml')

    assert response.status_code == 200
    assert 'xml' in response.content_type
    ET.fromstring(response.data.decode())


def test_sitemap_route_includes_published_post_url(app, admin_user, db_session):
    slug = _published_post(app, admin_user)
    client = app.test_client()
    response = client.get('/sitemap.xml')
    body = response.data.decode()

    assert response.status_code == 200
    assert f'https://test.example.com/post/{slug}' in body


def test_sitemap_route_excludes_draft(app, admin_user, db_session):
    with app.app_context():
        post = Post(
            title='Draft Route',
            content='No publicado.',
            slug='draft-route-sitemap',
            user_id=admin_user,
        )
        db.session.add(post)
        db.session.commit()

    client = app.test_client()
    response = client.get('/sitemap.xml')
    body = response.data.decode()

    assert response.status_code == 200
    assert 'draft-route-sitemap' not in body
