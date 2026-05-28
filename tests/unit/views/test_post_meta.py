"""Tests de meta tags sociales en detalle de post."""

from __future__ import annotations

import json
import re

from models import db
from models.post import Post


def _published_post(app, admin_user, **kwargs) -> str:
    with app.app_context():
        post = Post(
            title=kwargs.pop('title', 'Post SEO'),
            content=kwargs.pop('content', 'Contenido del artículo.'),
            slug=kwargs.pop('slug', 'post-seo-meta'),
            user_id=admin_user,
            summary=kwargs.pop('summary', None),
            **kwargs,
        )
        post.publish()
        db.session.add(post)
        db.session.commit()
        return post.slug


def test_post_detail_emits_open_graph_and_twitter_tags(app, admin_user, db_session):
    slug = _published_post(
        app,
        admin_user,
        title='Time Machine Tips',
        summary='Cómo gestionar copias de backup',
    )
    client = app.test_client()
    response = client.get(f'/post/{slug}')
    html = response.data.decode()

    assert response.status_code == 200
    assert 'property="og:type" content="article"' in html
    assert 'property="og:title" content="Time Machine Tips"' in html
    assert 'property="og:description" content="Cómo gestionar copias de backup"' in html
    assert f'property="og:url" content="https://test.example.com/post/{slug}"' in html
    assert 'property="og:image" content="https://test.example.com/static/images/og-default.jpg"' in html
    assert 'name="twitter:card" content="summary_large_image"' in html
    assert 'name="twitter:title" content="Time Machine Tips"' in html
    assert 'name="twitter:description" content="Cómo gestionar copias de backup"' in html
    assert 'name="twitter:image" content="https://test.example.com/static/images/og-default.jpg"' in html


def test_post_detail_meta_uses_og_companion(app, admin_user, db_session):
    import os

    from PIL import Image as PilImage
    from utils.og_image import sync_post_og_image

    with app.app_context():
        uploads = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(uploads, exist_ok=True)
        jpg_path = os.path.join(uploads, 'og-meta-test.jpg')
        PilImage.new('RGB', (900, 600), color=(12, 34, 56)).save(jpg_path, 'JPEG')

        post = Post(
            title='OG Companion',
            content='Intro\n\n![hero](/static/uploads/og-meta-test.jpg)',
            slug='og-companion-meta',
            user_id=admin_user,
        )
        post.publish()
        db.session.add(post)
        db.session.commit()
        sync_post_og_image(post)

    client = app.test_client()
    response = client.get('/post/og-companion-meta')
    html = response.data.decode()

    assert response.status_code == 200
    assert (
        'property="og:image" content="https://test.example.com/static/uploads/og-meta-test.og.jpg"'
        in html
    )
    assert (
        'name="twitter:image" content="https://test.example.com/static/uploads/og-meta-test.og.jpg"'
        in html
    )


def test_blog_listing_emits_open_graph_and_twitter_tags(app, admin_user, db_session):
    _published_post(app, admin_user)
    client = app.test_client()
    html = client.get('/blog').data.decode()

    assert 'property="og:type" content="website"' in html
    assert 'property="og:title" content="EdeFrutos Blog"' in html
    assert 'property="og:url" content="https://test.example.com/blog"' in html
    assert 'property="og:image" content="https://test.example.com/static/images/og-default.jpg"' in html
    assert 'name="twitter:card" content="summary_large_image"' in html
    assert 'name="twitter:title" content="EdeFrutos Blog"' in html
    assert 'name="twitter:image" content="https://test.example.com/static/images/og-default.jpg"' in html
    assert 'property="og:description"' in html
    assert 'name="twitter:description"' in html


def _extract_json_ld(html: str) -> dict:
    match = re.search(
        r'<script type="application/ld\+json">(.*?)</script>',
        html,
        re.DOTALL,
    )
    assert match is not None
    return json.loads(match.group(1))


def test_blog_listing_emits_website_json_ld(app, admin_user, db_session):
    _published_post(app, admin_user)
    client = app.test_client()
    html = client.get('/blog').data.decode()

    data = _extract_json_ld(html)
    types = {node['@type'] for node in data['@graph']}

    assert types == {'WebSite', 'CollectionPage'}
    website = next(n for n in data['@graph'] if n['@type'] == 'WebSite')
    assert website['name'] == 'EdeFrutos Blog'
    assert website['url'] == 'https://test.example.com/blog'
    assert website['image'] == 'https://test.example.com/static/images/og-default.jpg'
    assert 'description' in website


def test_blog_listing_page_two_omits_json_ld(app, admin_user, db_session):
    for i in range(6):
        _published_post(
            app,
            admin_user,
            title=f'Paginación {i}',
            slug=f'paginacion-post-{i}',
        )
    client = app.test_client()
    html = client.get('/blog?page=2').data.decode()

    assert 'application/ld+json' not in html


def test_post_detail_emits_blogposting_json_ld(app, admin_user, db_session):
    slug = _published_post(
        app,
        admin_user,
        title='Structured Data Post',
        summary='Descripción para rich results',
    )
    client = app.test_client()
    response = client.get(f'/post/{slug}')
    html = response.data.decode()

    assert response.status_code == 200
    match = re.search(
        r'<script type="application/ld\+json">(.*?)</script>',
        html,
        re.DOTALL,
    )
    assert match is not None
    data = json.loads(match.group(1))

    assert data['@type'] == 'BlogPosting'
    assert data['headline'] == 'Structured Data Post'
    assert data['description'] == 'Descripción para rich results'
    assert data['url'] == f'https://test.example.com/post/{slug}'
    assert data['image'].startswith('https://test.example.com/')
    assert data['author']['name']
    assert 'datePublished' in data
    assert 'dateModified' in data
