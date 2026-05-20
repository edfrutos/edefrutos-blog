"""
Generador de ficheros WXR (WordPress eXtended RSS 1.2).
Compatible con el importador nativo de WordPress (Herramientas → Importar → WordPress).
"""
from datetime import datetime, timezone
from typing import Any
import markdown as md_lib
from xml.etree.ElementTree import Element, SubElement, tostring
import xml.etree.ElementTree as ET


# Namespaces WXR estándar
NS = {
    'excerpt':  'http://wordpress.org/export/1.2/excerpt/',
    'content':  'http://purl.org/rss/1.0/modules/content/',
    'wfw':      'http://wellformedweb.org/CommentAPI/',
    'dc':       'http://purl.org/dc/elements/1.1/',
    'wp':       'http://wordpress.org/export/1.2/',
}

# Registrar namespaces para que ET los use con prefijos limpios
for prefix, uri in NS.items():
    ET.register_namespace(prefix, uri)


def _ns(prefix: str, tag: str) -> str:
    return f'{{{NS[prefix]}}}{tag}'


def _cdata(text: str) -> str:
    """Envuelve texto en CDATA. ET no soporta CDATA nativo; lo marcamos con un placeholder."""
    return f'<![CDATA[{text or ""}]]>'


def _wp_date(dt: datetime | None) -> str:
    """Formatea fecha al estilo WordPress: 2026-05-17 10:30:00"""
    if dt is None:
        dt = datetime.utcnow()
    return dt.strftime('%Y-%m-%d %H:%M:%S')


def _wp_date_gmt(dt: datetime | None) -> str:
    return _wp_date(dt)


def _md_to_html(text: str) -> str:
    """Convierte Markdown a HTML con extensiones básicas."""
    return md_lib.markdown(
        text or '',
        extensions=['fenced_code', 'tables', 'nl2br', 'toc'],
    )


def generate_wxr(posts: list[Any], site_url: str = 'https://example.com',
                 site_title: str = 'Blog exportado') -> bytes:
    """
    Genera el XML WXR a partir de una lista de objetos Post.

    Devuelve bytes UTF-8 listos para enviar como descarga.
    """
    # WordPress espera CDATA en varios campos, pero xml.etree.ElementTree
    # no lo soporta de forma nativa. Generamos el XML como string y
    # sustituimos los placeholders manualmente al final.

    site_url = site_url.rstrip('/')

    lines = []
    lines.append('<?xml version="1.0" encoding="UTF-8" ?>')
    lines.append(
        '<rss version="2.0"'
        ' xmlns:excerpt="http://wordpress.org/export/1.2/excerpt/"'
        ' xmlns:content="http://purl.org/rss/1.0/modules/content/"'
        ' xmlns:wfw="http://wellformedweb.org/CommentAPI/"'
        ' xmlns:dc="http://purl.org/dc/elements/1.1/"'
        ' xmlns:wp="http://wordpress.org/export/1.2/"'
        '>'
    )
    lines.append('<channel>')

    # ── Cabecera del canal ───────────────────────────────────────────────────
    lines.append(f'  <title>{_esc(site_title)}</title>')
    lines.append(f'  <link>{_esc(site_url)}</link>')
    lines.append(f'  <description>Exportación WXR generada por Flask Blog</description>')
    lines.append(f'  <pubDate>{_rfc822(datetime.utcnow())}</pubDate>')
    lines.append(f'  <language>es-ES</language>')
    lines.append(f'  <wp:wxr_version>1.2</wp:wxr_version>')
    lines.append(f'  <wp:base_site_url>{_esc(site_url)}</wp:base_site_url>')
    lines.append(f'  <wp:base_blog_url>{_esc(site_url)}</wp:base_blog_url>')

    # ── Autores únicos ───────────────────────────────────────────────────────
    authors_seen = set()
    for post in posts:
        if post.author and post.author.username not in authors_seen:
            authors_seen.add(post.author.username)
            a = post.author
            lines.append('  <wp:author>')
            lines.append(f'    <wp:author_id>{a.id}</wp:author_id>')
            lines.append(f'    <wp:author_login><![CDATA[{a.username}]]></wp:author_login>')
            lines.append(f'    <wp:author_email><![CDATA[{a.email}]]></wp:author_email>')
            lines.append(f'    <wp:author_display_name><![CDATA[{a.full_name}]]></wp:author_display_name>')
            lines.append(f'    <wp:author_first_name><![CDATA[{a.first_name or ""}]]></wp:author_first_name>')
            lines.append(f'    <wp:author_last_name><![CDATA[{a.last_name or ""}]]></wp:author_last_name>')
            lines.append('  </wp:author>')

    # ── Items (posts) ────────────────────────────────────────────────────────
    for post in posts:
        html_content = _md_to_html(post.content)
        wp_status = 'publish' if post.is_published else 'draft'
        post_date = post.published_at or post.created_at
        author_login = post.author.username if post.author else 'admin'
        post_url = f'{site_url}/{post.slug}/'

        lines.append('  <item>')
        lines.append(f'    <title>{_esc(post.title)}</title>')
        lines.append(f'    <link>{_esc(post_url)}</link>')
        lines.append(f'    <pubDate>{_rfc822(post_date)}</pubDate>')
        lines.append(f'    <dc:creator><![CDATA[{author_login}]]></dc:creator>')
        lines.append(f'    <guid isPermaLink="false">{_esc(post_url)}</guid>')
        lines.append(f'    <description></description>')
        lines.append(f'    <content:encoded><![CDATA[{html_content}]]></content:encoded>')
        lines.append(f'    <excerpt:encoded><![CDATA[{post.summary or ""}]]></excerpt:encoded>')
        lines.append(f'    <wp:post_id>{post.id}</wp:post_id>')
        lines.append(f'    <wp:post_date><![CDATA[{_wp_date(post_date)}]]></wp:post_date>')
        lines.append(f'    <wp:post_date_gmt><![CDATA[{_wp_date_gmt(post_date)}]]></wp:post_date_gmt>')
        lines.append(f'    <wp:comment_status><![CDATA[open]]></wp:comment_status>')
        lines.append(f'    <wp:ping_status><![CDATA[open]]></wp:ping_status>')
        lines.append(f'    <wp:post_name><![CDATA[{post.slug}]]></wp:post_name>')
        lines.append(f'    <wp:status><![CDATA[{wp_status}]]></wp:status>')
        lines.append(f'    <wp:post_parent>0</wp:post_parent>')
        lines.append(f'    <wp:menu_order>0</wp:menu_order>')
        lines.append(f'    <wp:post_type><![CDATA[post]]></wp:post_type>')
        lines.append(f'    <wp:post_password><![CDATA[]]></wp:post_password>')
        lines.append(f'    <wp:is_sticky>0</wp:is_sticky>')

        # Tags → categorías de tipo post_tag
        for tag in post.tag_list:
            safe_tag = tag.lower().replace(' ', '-')
            lines.append(
                f'    <category domain="post_tag" nicename="{_esc(safe_tag)}">'
                f'<![CDATA[{tag}]]></category>'
            )

        # Post destacado → categoría "featured"
        if post.is_featured:
            lines.append(
                '    <category domain="category" nicename="featured">'
                '<![CDATA[Destacado]]></category>'
            )

        lines.append('  </item>')

    lines.append('</channel>')
    lines.append('</rss>')

    return '\n'.join(lines).encode('utf-8')


# ── Helpers ──────────────────────────────────────────────────────────────────

def _esc(text: str) -> str:
    """Escapa caracteres especiales XML básicos (para atributos y texto plano)."""
    if not text:
        return ''
    return (
        text
        .replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('"', '&quot;')
    )


def _rfc822(dt: datetime | None) -> str:
    """Fecha en formato RFC 822 que usa RSS: Mon, 17 May 2026 10:00:00 +0000"""
    if dt is None:
        dt = datetime.utcnow()
    return dt.strftime('%a, %d %b %Y %H:%M:%S +0000')
