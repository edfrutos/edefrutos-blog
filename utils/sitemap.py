"""Generación de sitemap.xml dinámico para crawlers."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import cast
from xml.etree import ElementTree as ET

from flask import url_for
from sqlalchemy import func

from models import db
from models.post import Post
from utils.post_search import published_tags
from utils.url_helpers import absolute_url

SITEMAP_NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'


@dataclass(frozen=True)
class SitemapEntry:
    """Entrada de URL para el sitemap."""

    loc: str
    lastmod: str | None = None


def format_lastmod(dt: datetime) -> str:
    """Formatea datetime como fecha W3C (YYYY-MM-DD) en UTC."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).strftime('%Y-%m-%d')


def collect_sitemap_urls() -> list[SitemapEntry]:
    """Recopila URLs públicas indexables con lastmod opcional."""
    latest = (
        db.session.query(func.max(Post.updated_at))
        .filter(Post.is_published.is_(True))
        .scalar()
    )
    static_lastmod = format_lastmod(latest) if latest else None

    entries: list[SitemapEntry] = [
        SitemapEntry(
            loc=absolute_url(url_for('main.blog')),
            lastmod=static_lastmod,
        ),
        SitemapEntry(
            loc=absolute_url(url_for('main.contact')),
            lastmod=static_lastmod,
        ),
    ]

    posts = cast(
        list[Post],
        Post.query.filter_by(is_published=True)
        .order_by(Post.published_at.desc())
        .all(),
    )
    for post in posts:
        entries.append(
            SitemapEntry(
                loc=absolute_url(url_for('main.post_detail', slug=post.slug)),
                lastmod=format_lastmod(post.updated_at),
            )
        )

    for tag in published_tags().values():
        entries.append(
            SitemapEntry(
                loc=absolute_url(url_for('main.tag_posts', slug=tag.slug)),
                lastmod=format_lastmod(tag.updated_at),
            )
        )

    return entries


def render_sitemap_xml(entries: list[SitemapEntry]) -> str:
    """Renderiza entradas como documento XML sitemap.org válido."""
    ET.register_namespace('', SITEMAP_NS)
    urlset = ET.Element('urlset')
    urlset.set('xmlns', SITEMAP_NS)

    for entry in entries:
        url_el = ET.SubElement(urlset, 'url')
        loc_el = ET.SubElement(url_el, 'loc')
        loc_el.text = entry.loc
        if entry.lastmod is not None:
            lastmod_el = ET.SubElement(url_el, 'lastmod')
            lastmod_el.text = entry.lastmod

    return ET.tostring(urlset, encoding='unicode', xml_declaration=True)
