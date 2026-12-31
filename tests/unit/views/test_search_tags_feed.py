"""Tests HTTP de /buscar, /etiqueta/<slug> y /feed.xml."""

from __future__ import annotations

from xml.etree import ElementTree as ET

import pytest

from models import db
from models.post import Post

CONTENT = '{http://purl.org/rss/1.0/modules/content/}encoded'


@pytest.fixture
def client(app):
    return app.test_client()


def _post(user_id: int, slug: str, *, publish: bool = True, **kwargs) -> int:
    post = Post(
        title=kwargs.pop('title', slug), content=kwargs.pop('content', 'Texto.'),
        slug=slug, user_id=user_id, **kwargs,
    )
    if publish:
        post.publish()
    db.session.add(post)
    db.session.commit()
    return post.id


# ── Buscador ─────────────────────────────────────────────────────────────────

def test_search_page_without_query(client):
    html = client.get('/buscar').get_data(as_text=True)
    assert 'role="search"' in html
    assert 'noindex' in html
    assert 'Sin resultados' not in html


def test_search_results_and_count(client, admin_user):
    _post(admin_user, 'uno', title='Diseño con Divi')
    _post(admin_user, 'dos', title='Otra entrada')
    html = client.get('/buscar?q=diseno').get_data(as_text=True)
    assert 'Diseño con Divi' in html
    assert 'Otra entrada' not in html
    assert '1 artículo con «diseno»' in html


def test_search_escapes_query(client):
    html = client.get('/buscar', query_string={'q': '"><script>x</script>'}).get_data(as_text=True)
    assert '<script>x' not in html
    assert 'Sin resultados' in html


def test_search_pagination_keeps_query(client, admin_user):
    for number in range(6):
        _post(admin_user, f'p{number}', title=f'Flask & más {number}')
    html = client.get('/buscar', query_string={'q': 'flask más'}).get_data(as_text=True)
    assert 'q=flask+m%C3%A1s' in html and 'page=2' in html
    page_two = client.get('/buscar', query_string={'q': 'flask más', 'page': 2})
    assert page_two.get_data(as_text=True).count('<article') == 1


def test_search_does_not_find_drafts(client, admin_user):
    _post(admin_user, 'oculta', title='Borrador oculto', publish=False)
    assert 'Borrador oculto' not in client.get('/buscar?q=oculto').get_data(as_text=True)


# ── Etiquetas ────────────────────────────────────────────────────────────────

def test_tags_link_to_their_page(client, admin_user):
    _post(admin_user, 'uno', tags='Diseño Web')
    for url in ('/blog', '/post/uno', '/etiqueta/diseno-web'):
        assert 'href="/etiqueta/diseno-web"' in client.get(url).get_data(as_text=True)


def test_tag_page_lists_exact_tag_only(client, admin_user):
    _post(admin_user, 'uno', title='Entrada de IA', tags='IA')
    _post(admin_user, 'dos', title='Entrada de guias', tags='Guía')
    html = client.get('/etiqueta/ia').get_data(as_text=True)
    assert '<title>Artículos sobre IA' in html
    assert '<h1 class="page-title">Artículos sobre IA</h1>' in html
    assert 'Entrada de IA' in html and 'Entrada de guias' not in html
    assert '<link rel="canonical" href="https://test.example.com/etiqueta/ia">' in html
    assert 'BreadcrumbList' in html


def test_tag_page_pagination(client, admin_user):
    for number in range(6):
        _post(admin_user, f'p{number}', tags='Flask')
    assert 'href="/etiqueta/flask?page=2"' in client.get('/etiqueta/flask').get_data(as_text=True)
    html = client.get('/etiqueta/flask?page=2').get_data(as_text=True)
    assert html.count('<article') == 1
    assert 'rel="canonical" href="https://test.example.com/etiqueta/flask?page=2"' in html


def test_tag_page_redirects_to_slug_and_404(client, admin_user):
    _post(admin_user, 'uno', tags='Diseño')
    _post(admin_user, 'dos', tags='Privada', publish=False)
    response = client.get('/etiqueta/Diseño')
    assert response.status_code == 301
    assert response.location.endswith('/etiqueta/diseno')
    assert client.get('/etiqueta/privada').status_code == 404
    assert client.get('/etiqueta/***').status_code == 404


def test_symbol_only_tag_is_not_a_link(client, admin_user):
    _post(admin_user, 'uno', tags='***')
    assert '<span class="badge badge-info">***</span>' in client.get('/blog').get_data(as_text=True)


def test_preview_tags_are_not_links(logged_in_client, admin_user):
    post_id = _post(admin_user, 'uno', tags='Nueva', publish=False)
    html = logged_in_client.get(f'/admin/post/{post_id}/preview').get_data(as_text=True)
    assert '<span class="badge badge-info">Nueva</span>' in html


def test_sitemap_includes_tag_pages(client, admin_user):
    _post(admin_user, 'uno', tags='Diseño')
    assert 'https://test.example.com/etiqueta/diseno' in client.get('/sitemap.xml').get_data(as_text=True)


# ── RSS ──────────────────────────────────────────────────────────────────────

def test_feed_item(client, admin_user):
    _post(
        admin_user, 'uno', title='Uno & <dos>', tags='Flask, IA', summary='Resumen',
        content='Hola **mundo** [aquí](/contacto)\x0b',
    )
    _post(admin_user, 'oculta', title='Oculta', publish=False)
    response = client.get('/feed.xml')
    assert response.mimetype == 'application/rss+xml'
    items = ET.fromstring(response.data).findall('channel/item')
    assert [item.findtext('title') for item in items] == ['Uno & <dos>']
    item = items[0]
    assert item.findtext('link') == 'https://test.example.com/post/uno'
    assert item.findtext('description') == 'Resumen'
    assert (item.findtext('pubDate') or '').endswith('GMT')
    assert [node.text for node in item.findall('category')] == ['Flask', 'IA']
    body = item.findtext(CONTENT) or ''
    assert '<strong>mundo</strong>' in body
    assert 'href="https://test.example.com/contacto"' in body


def test_feed_adds_featured_image_once(client, admin_user):
    image = 'https://img.example.com/a.jpg'
    _post(admin_user, 'dentro', content=f'![a]({image})')
    post_id = _post(admin_user, 'fuera', content='Sin imagen')
    post = db.session.get(Post, post_id)
    assert post is not None
    post.featured_image_url = image
    db.session.commit()
    items = ET.fromstring(client.get('/feed.xml').data).findall('channel/item')
    for item in items:
        assert (item.findtext(CONTENT) or '').count(f'src="{image}"') == 1


def test_feed_limit_empty_and_etag(client, admin_user):
    assert ET.fromstring(client.get('/feed.xml').data).findall('channel/item') == []
    for number in range(22):
        _post(admin_user, f'p{number}')
    response = client.get('/feed.xml')
    items = ET.fromstring(response.data).findall('channel/item')
    assert len(items) == 20
    assert items[0].findtext('title') == 'p21'
    again = client.get('/feed.xml', headers={'If-None-Match': response.headers['ETag']})
    assert again.status_code == 304


def test_feed_is_not_changed_by_visits(client, admin_user):
    _post(admin_user, 'uno')
    before = client.get('/feed.xml').data
    client.get('/post/uno')
    assert client.get('/feed.xml').data == before


def test_pages_advertise_feed(client):
    html = client.get('/blog').get_data(as_text=True)
    assert 'type="application/rss+xml"' in html
    assert 'href="https://test.example.com/feed.xml"' in html
    assert '<a href="/feed.xml">RSS</a>' in html


# ── Entradas relacionadas ────────────────────────────────────────────────────

def test_post_shows_related_posts(client, admin_user):
    _post(admin_user, 'uno', tags='Flask')
    _post(admin_user, 'dos', title='Otra <de> Flask', tags='flask')
    html = client.get('/post/uno').get_data(as_text=True)
    assert 'Sigue leyendo' in html
    assert '<a href="/post/dos">Otra &lt;de&gt; Flask</a>' in html


def test_post_without_related_posts_hides_section(client, admin_user):
    _post(admin_user, 'uno', tags='Flask')
    _post(admin_user, 'dos', tags='Cocina')
    assert 'Sigue leyendo' not in client.get('/post/uno').get_data(as_text=True)


def test_draft_preview_shows_related_posts(logged_in_client, admin_user):
    _post(admin_user, 'uno', title='Entrada publicada', tags='Flask')
    draft = _post(admin_user, 'dos', tags='Flask', publish=False)
    html = logged_in_client.get(f'/admin/post/{draft}/preview').get_data(as_text=True)
    assert 'Sigue leyendo' in html
    assert 'Entrada publicada' in html
