"""Tests unitarios de helpers SEO."""

from __future__ import annotations

from models import db
from models.post import Post
from config.config import Config
from utils.seo_helpers import (
    Breadcrumb,
    blog_breadcrumb_json_ld,
    blog_canonical_url,
    breadcrumb_list_json_ld,
    default_og_image_url,
    plain_text_from_markdown,
    post_blogposting_json_ld,
    post_breadcrumb_json_ld,
    post_meta_description,
    post_social_image_url,
    site_listing_json_ld,
    site_listing_og_url,
    site_meta_description,
    site_meta_title,
    truncate_meta_description,
)


def test_truncate_meta_description_short_text():
    text = 'Texto corto.'
    assert truncate_meta_description(text) == text


def test_truncate_meta_description_long_text():
    text = 'palabra ' * 40
    result = truncate_meta_description(text, max_len=50)
    assert len(result) <= 50
    assert result.endswith('…')


def test_plain_text_from_markdown_strips_markup():
    md = '## Título\n\n![alt](img.jpg)\n\nPárrafo con **negrita**.'
    assert 'Título' in plain_text_from_markdown(md)
    assert 'Párrafo con negrita' in plain_text_from_markdown(md)
    assert '![' not in plain_text_from_markdown(md)


def test_post_meta_description_prefers_summary(app, admin_user, db_session):
    with app.app_context():
        post = Post(
            title='T',
            content='Contenido largo ' * 20,
            slug='meta-summary',
            user_id=admin_user,
            summary='Resumen del post',
        )
        assert post_meta_description(post) == 'Resumen del post'


def test_post_meta_description_falls_back_to_content(app, admin_user, db_session):
    with app.app_context():
        post = Post(
            title='T',
            content='## Hola\n\nExtracto desde markdown.',
            slug='meta-content',
            user_id=admin_user,
        )
        desc = post_meta_description(post)
        assert 'Extracto desde markdown' in desc


def test_post_social_image_url_uses_default_without_featured(app, admin_user, db_session):
    with app.app_context():
        post = Post(
            title='T',
            content='Sin imagen',
            slug='meta-default-img',
            user_id=admin_user,
        )
        url = post_social_image_url(post)
        assert url == 'https://test.example.com/static/images/og-default.jpg'


def test_post_social_image_url_uses_featured_absolute(app, admin_user, db_session):
    import os

    with app.app_context():
        uploads = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(uploads, exist_ok=True)
        demo_path = os.path.join(uploads, 'seo-featured-only.jpg')
        with open(demo_path, 'wb') as handle:
            handle.write(b'x')

        post = Post(
            title='T',
            content='Sin imagen',
            slug='meta-featured-img',
            user_id=admin_user,
        )
        post.featured_image_url = 'uploads/seo-featured-only.jpg'
        url = post_social_image_url(post)
        assert url == 'https://test.example.com/static/uploads/seo-featured-only.jpg'


def test_post_social_image_url_prefers_og_companion(app, admin_user, db_session):
    import os

    with app.app_context():
        uploads = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(uploads, exist_ok=True)
        with open(os.path.join(uploads, 'seo-demo.jpg'), 'wb') as handle:
            handle.write(b'x')
        with open(os.path.join(uploads, 'seo-demo.og.jpg'), 'wb') as handle:
            handle.write(b'y')

        post = Post(
            title='T',
            content='Sin imagen',
            slug='meta-og-companion',
            user_id=admin_user,
        )
        post.featured_image_url = 'uploads/seo-demo.jpg'
        url = post_social_image_url(post)
        assert url == 'https://test.example.com/static/uploads/seo-demo.og.jpg'


def test_site_meta_title_default(app):
    with app.app_context():
        assert site_meta_title() == 'PublicaBlog'


def test_site_meta_description_truncates(app):
    with app.app_context():
        desc = site_meta_description()
        assert len(desc) <= 160
        assert desc == Config.APP_TAGLINE


def test_site_listing_og_url_uses_blog(app):
    with app.app_context():
        assert site_listing_og_url() == 'https://test.example.com/blog'


def test_default_og_image_url_absolute(app):
    with app.app_context():
        assert default_og_image_url() == (
            'https://test.example.com/static/images/og-default.jpg'
        )


def test_post_blogposting_json_ld_fields(app, admin_user, db_session):
    with app.app_context():
        post = Post(
            title='JSON-LD Title',
            content='Contenido del artículo.',
            slug='json-ld-post',
            user_id=admin_user,
            summary='Resumen SEO',
        )
        post.publish()
        db.session.add(post)
        db.session.commit()

        data = post_blogposting_json_ld(post)

        assert data['@context'] == 'https://schema.org'
        assert data['@type'] == 'BlogPosting'
        assert data['headline'] == 'JSON-LD Title'
        assert data['description'] == 'Resumen SEO'
        assert data['url'] == 'https://test.example.com/post/json-ld-post'
        assert data['mainEntityOfPage']['@id'] == data['url']
        assert data['image'] == 'https://test.example.com/static/images/og-default.jpg'
        assert data['author']['@type'] == 'Person'
        assert data['author']['name']
        assert data['datePublished'].endswith('Z')
        assert data['dateModified'].endswith('Z')
        assert data['inLanguage'] == 'es-ES'


def test_site_listing_json_ld_graph(app):
    with app.app_context():
        data = site_listing_json_ld()

        assert data['@context'] == 'https://schema.org'
        assert len(data['@graph']) == 2

        website = data['@graph'][0]
        collection = data['@graph'][1]

        assert website['@type'] == 'WebSite'
        assert website['@id'] == 'https://test.example.com/blog#website'
        assert website['url'] == 'https://test.example.com/blog'
        assert website['name'] == 'PublicaBlog'
        assert website['description'] == Config.APP_TAGLINE
        assert website['image'] == (
            'https://test.example.com/static/images/og-default.jpg'
        )
        assert website['inLanguage'] == 'es-ES'

        assert collection['@type'] == 'CollectionPage'
        assert collection['@id'] == 'https://test.example.com/blog#webpage'
        assert collection['url'] == 'https://test.example.com/blog'
        assert collection['isPartOf'] == {'@id': website['@id']}


def test_blog_canonical_url_page_one_has_no_page_param(app):
    with app.app_context():
        assert blog_canonical_url(1) == 'https://test.example.com/blog'


def test_blog_canonical_url_paginated_is_self_referencing(app):
    with app.app_context():
        assert blog_canonical_url(3) == 'https://test.example.com/blog?page=3'


def test_breadcrumb_list_json_ld_numbers_levels_in_order():
    data = breadcrumb_list_json_ld([
        Breadcrumb('Inicio', 'https://a.test/'),
        Breadcrumb('Sección', 'https://a.test/s'),
        Breadcrumb('Página', 'https://a.test/s/p'),
    ])

    assert [(i['position'], i['name'], i['item']) for i in data['itemListElement']] == [
        (1, 'Inicio', 'https://a.test/'),
        (2, 'Sección', 'https://a.test/s'),
        (3, 'Página', 'https://a.test/s/p'),
    ]


def test_blog_breadcrumb_last_item_matches_canonical(app):
    with app.app_context():
        items = blog_breadcrumb_json_ld(2)['itemListElement']
        assert items[-1]['item'] == blog_canonical_url(2)


def test_blog_breadcrumb_json_ld_page_one(app):
    with app.app_context():
        data = blog_breadcrumb_json_ld(1)

        assert data['@context'] == 'https://schema.org'
        assert data['@type'] == 'BreadcrumbList'
        items = data['itemListElement']
        assert len(items) == 1
        assert items[0] == {
            '@type': 'ListItem',
            'position': 1,
            'name': 'Inicio',
            'item': 'https://test.example.com/blog',
        }


def test_blog_breadcrumb_json_ld_page_two_adds_page_level(app):
    with app.app_context():
        data = blog_breadcrumb_json_ld(2)

        items = data['itemListElement']
        assert len(items) == 2
        assert items[0]['name'] == 'Inicio'
        assert items[0]['position'] == 1
        assert items[1] == {
            '@type': 'ListItem',
            'position': 2,
            'name': 'Página 2',
            'item': 'https://test.example.com/blog?page=2',
        }


def test_post_breadcrumb_json_ld_fields(app, admin_user, db_session):
    with app.app_context():
        post = Post(
            title='Breadcrumb Post',
            content='Contenido.',
            slug='breadcrumb-post',
            user_id=admin_user,
        )
        post.publish()
        db.session.add(post)
        db.session.commit()

        data = post_breadcrumb_json_ld(post)

        assert data['@type'] == 'BreadcrumbList'
        items = data['itemListElement']
        assert len(items) == 2
        assert items[0] == {
            '@type': 'ListItem',
            'position': 1,
            'name': 'Inicio',
            'item': 'https://test.example.com/blog',
        }
        assert items[1] == {
            '@type': 'ListItem',
            'position': 2,
            'name': 'Breadcrumb Post',
            'item': 'https://test.example.com/post/breadcrumb-post',
        }


def test_plain_text_from_markdown_strips_image_classes():
    text = plain_text_from_markdown('![Foto](/static/uploads/a.jpg){.full}La línea de comandos')
    assert text == 'La línea de comandos'
