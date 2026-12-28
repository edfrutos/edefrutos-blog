"""Canal RSS 2.0 con las últimas entradas publicadas."""

from __future__ import annotations

import re
from collections.abc import Sequence
from datetime import datetime, timezone
from email.utils import format_datetime
from html import escape
from xml.etree import ElementTree as ET

from flask import url_for
from sqlalchemy import select

from models import db
from models.post import Post
from utils.destinations.payload import build_post_payload
from utils.seo_helpers import site_listing_og_url, site_meta_description, site_meta_title
from utils.url_helpers import absolute_url

FEED_MAX_POSTS = 20

ATOM_NS = 'http://www.w3.org/2005/Atom'
CONTENT_NS = 'http://purl.org/rss/1.0/modules/content/'
DC_NS = 'http://purl.org/dc/elements/1.1/'

# Caracteres que XML 1.0 no admite: uno solo dejaría ilegible todo el canal
_XML_INVALID_RE = re.compile('[^\t\n\r\u0020-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]')


def _rfc822(value: datetime) -> str:
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return format_datetime(value.astimezone(timezone.utc), usegmt=True)


def _add(parent: ET.Element, tag: str, text: str) -> ET.Element:
    element = ET.SubElement(parent, tag)
    element.text = _XML_INVALID_RE.sub('', text)
    return element


def collect_feed_posts() -> Sequence[Post]:
    """Últimas entradas publicadas, de la más reciente a la más antigua."""
    return db.session.scalars(
        select(Post)
        .where(Post.is_published.is_(True))
        .order_by(Post.published_at.desc())
        .limit(FEED_MAX_POSTS)
    ).all()


def _feed_content(post: Post, html: str) -> str:
    """HTML de la entrada, con la imagen destacada delante si el texto no la incluye."""
    image = post.featured_image_url
    if not image:
        return html
    src = escape(absolute_url(image))
    if f'src="{src}"' in html:
        return html
    return f'<p><img src="{src}" alt=""></p>\n{html}'


def render_feed_xml(posts: Sequence[Post]) -> str:
    """Documento RSS 2.0 con el texto completo y URLs absolutas."""
    ET.register_namespace('atom', ATOM_NS)
    ET.register_namespace('content', CONTENT_NS)
    ET.register_namespace('dc', DC_NS)

    rss = ET.Element('rss', {'version': '2.0'})
    channel = ET.SubElement(rss, 'channel')
    _add(channel, 'title', site_meta_title())
    _add(channel, 'link', site_listing_og_url())
    _add(channel, 'description', site_meta_description())
    _add(channel, 'language', 'es-ES')
    ET.SubElement(channel, f'{{{ATOM_NS}}}link', {
        'href': absolute_url(url_for('main.feed')),
        'rel': 'self',
        'type': 'application/rss+xml',
    })
    if posts:
        _add(channel, 'lastBuildDate', _rfc822(max(post.updated_at for post in posts)))

    for post in posts:
        payload = build_post_payload(post)
        link = absolute_url(url_for('main.post_detail', slug=post.slug))
        item = ET.SubElement(channel, 'item')
        _add(item, 'title', payload.title)
        _add(item, 'link', link)
        _add(item, 'guid', link).set('isPermaLink', 'true')
        _add(item, 'pubDate', _rfc822(post.published_at or post.created_at))
        _add(item, f'{{{DC_NS}}}creator', post.author.full_name)
        for tag in payload.tags:
            _add(item, 'category', tag)
        _add(item, 'description', payload.excerpt)
        _add(item, f'{{{CONTENT_NS}}}encoded', _feed_content(post, payload.content_html))

    return ET.tostring(rss, encoding='unicode', xml_declaration=True)
