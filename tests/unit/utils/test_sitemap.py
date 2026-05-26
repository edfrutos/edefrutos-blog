"""Tests unitarios de generación de sitemap.xml."""

from __future__ import annotations

from datetime import datetime, timezone
from xml.etree import ElementTree as ET

from models import db
from models.post import Post
from utils.sitemap import collect_sitemap_urls, format_lastmod, render_sitemap_xml

SITEMAP_NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'


def _published_post(app, admin_user, **kwargs) -> Post:
    with app.app_context():
        post = Post(
            title=kwargs.pop('title', 'Post Sitemap'),
            content=kwargs.pop('content', 'Contenido.'),
            slug=kwargs.pop('slug', 'post-sitemap'),
            user_id=admin_user,
            **kwargs,
        )
        post.publish()
        db.session.add(post)
        db.session.commit()
        db.session.refresh(post)
        return post


def _draft_post(app, admin_user, slug: str = 'draft-sitemap') -> Post:
    with app.app_context():
        post = Post(
            title='Draft',
            content='Borrador.',
            slug=slug,
            user_id=admin_user,
        )
        db.session.add(post)
        db.session.commit()
        return post


def _parse_sitemap(xml: str) -> ET.Element:
    return ET.fromstring(xml)


def _url_elements(root: ET.Element) -> list[ET.Element]:
    return list(root.findall(f'{{{SITEMAP_NS}}}url'))


def _loc_text(url_el: ET.Element) -> str:
    loc = url_el.find(f'{{{SITEMAP_NS}}}loc')
    assert loc is not None and loc.text is not None
    return loc.text


def _lastmod_text(url_el: ET.Element) -> str | None:
    lastmod = url_el.find(f'{{{SITEMAP_NS}}}lastmod')
    return lastmod.text if lastmod is not None else None


def test_render_sitemap_xml_includes_published_post(app, admin_user, db_session):
    post = _published_post(app, admin_user, slug='published-sitemap-post')
    with app.app_context():
        xml = render_sitemap_xml(collect_sitemap_urls())

    assert f'https://test.example.com/post/{post.slug}' in xml
    assert '<lastmod>' in xml
    assert format_lastmod(post.updated_at) in xml


def test_render_sitemap_xml_excludes_unpublished(app, admin_user, db_session):
    _draft_post(app, admin_user, slug='hidden-draft-post')
    with app.app_context():
        xml = render_sitemap_xml(collect_sitemap_urls())

    assert 'hidden-draft-post' not in xml


def test_render_sitemap_xml_includes_blog_and_contact(app, admin_user, db_session):
    with app.app_context():
        xml = render_sitemap_xml(collect_sitemap_urls())

    assert 'https://test.example.com/blog' in xml
    assert 'https://test.example.com/contacto' in xml


def test_render_sitemap_xml_no_pagination_urls(app, admin_user, db_session):
    _published_post(app, admin_user)
    with app.app_context():
        xml = render_sitemap_xml(collect_sitemap_urls())

    assert 'page=' not in xml


def test_static_pages_omit_lastmod_without_posts(app, admin_user, db_session):
    with app.app_context():
        xml = render_sitemap_xml(collect_sitemap_urls())
        root = _parse_sitemap(xml)

    for url_el in _url_elements(root):
        loc = _loc_text(url_el)
        if loc.endswith('/blog') or loc.endswith('/contacto'):
            assert _lastmod_text(url_el) is None


def test_static_pages_lastmod_from_latest_post(app, admin_user, db_session):
    older = _published_post(app, admin_user, slug='older-post')
    newer = _published_post(app, admin_user, slug='newer-post')

    with app.app_context():
        older_db = db.session.get(Post, older.id)
        newer_db = db.session.get(Post, newer.id)
        assert older_db is not None and newer_db is not None
        older_db.updated_at = datetime(2024, 1, 1, tzinfo=timezone.utc)
        newer_db.updated_at = datetime(2025, 6, 15, tzinfo=timezone.utc)
        db.session.commit()

        xml = render_sitemap_xml(collect_sitemap_urls())
        root = _parse_sitemap(xml)

    expected = '2025-06-15'
    blog_url = next(
        url_el for url_el in _url_elements(root) if _loc_text(url_el).endswith('/blog')
    )
    assert _lastmod_text(blog_url) == expected


def test_render_sitemap_valid_namespace(app, admin_user, db_session):
    with app.app_context():
        xml = render_sitemap_xml(collect_sitemap_urls())
        root = _parse_sitemap(xml)

    assert root.tag.endswith('urlset')
    assert SITEMAP_NS in root.tag or root.get('xmlns') == SITEMAP_NS
