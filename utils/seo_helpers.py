"""Helpers para meta tags sociales (Open Graph, Twitter Card)."""
from __future__ import annotations

import re
from datetime import datetime, timezone
from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, NamedTuple, cast

from flask import current_app, url_for

from config.config import Config
from utils.image_helpers import public_url_to_uploads_relative
from utils.og_image import og_url_for_jpeg
from utils.site_settings import get_site_identity
from utils.url_helpers import absolute_url

if TYPE_CHECKING:
    from models.post import Post

META_DESCRIPTION_MAX = 160
# Textos de un blog recién instalado, hasta que se guarden otros en «Ajustes del blog»
SITE_META_TITLE = Config.APP_NAME
SITE_META_DESCRIPTION = Config.APP_TAGLINE


def truncate_meta_description(text: str, max_len: int = META_DESCRIPTION_MAX) -> str:
    """Trunca texto plano para meta description sin cortar palabras."""
    cleaned = ' '.join(text.split())
    if len(cleaned) <= max_len:
        return cleaned
    cut = cleaned[: max_len - 1].rsplit(' ', 1)[0]
    return f'{cut}…'


def plain_text_from_markdown(content: str) -> str:
    """Extrae texto legible aproximado del Markdown del post."""
    text = re.sub(r'```.*?```', ' ', content, flags=re.DOTALL)
    text = re.sub(r'!\[[^\]]*\]\([^)]+\)', ' ', text)
    text = re.sub(r'\{:?\s*\.[\w-]+(?:\s+\.[\w-]+)*\s*\}', ' ', text)  # attr_list: {.full}
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'[#*`>_~|]', '', text)
    return ' '.join(text.split())


def post_meta_description(post: Post) -> str:
    """Descripción para og:description — summary o extracto del contenido."""
    if post.summary and post.summary.strip():
        return truncate_meta_description(post.summary.strip())
    return truncate_meta_description(plain_text_from_markdown(post.content))


def default_og_image_url() -> str:
    """URL absoluta de la imagen OG por defecto del sitio."""
    cfg = cast(dict[str, Any], current_app.config)
    rel = str(cfg.get('DEFAULT_OG_IMAGE', 'images/og-default.jpg'))
    return absolute_url(url_for('static', filename=rel))


def site_meta_title() -> str:
    """Nombre del blog: el guardado en los ajustes o el valor por defecto."""
    saved = get_site_identity().name
    if saved:
        return saved
    cfg = cast(dict[str, Any], current_app.config)
    return str(cfg.get('SITE_META_TITLE', SITE_META_TITLE))


def site_meta_description() -> str:
    """Descripción del blog: la guardada en los ajustes o el valor por defecto."""
    saved = get_site_identity().description
    if saved:
        return truncate_meta_description(saved)
    cfg = cast(dict[str, Any], current_app.config)
    raw = str(cfg.get('SITE_META_DESCRIPTION', SITE_META_DESCRIPTION))
    return truncate_meta_description(raw)


def site_listing_og_url() -> str:
    """URL canónica absoluta del listado principal (/blog)."""
    return absolute_url(url_for('main.blog'))


def post_social_image_url(post: Post) -> str:
    """URL absoluta para og:image / twitter:image (companion OG, featured o default)."""
    img = post.featured_image_url
    if img:
        if img.startswith(('http://', 'https://')):
            return img
        rel = public_url_to_uploads_relative(img)
        if rel:
            og_path = og_url_for_jpeg(rel)
            if og_path:
                return absolute_url(og_path)
        return absolute_url(img)
    return default_og_image_url()


def _iso8601_utc(dt: datetime) -> str:
    """Formatea datetime como ISO 8601 UTC con sufijo Z."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def post_blogposting_json_ld(post: Post) -> dict[str, Any]:
    """Dict JSON-LD Schema.org BlogPosting para detalle de post."""
    canonical = absolute_url(url_for('main.post_detail', slug=post.slug))
    author_name = post.author.full_name if post.author else 'Autor'
    published = post.published_at or post.created_at
    return {
        '@context': 'https://schema.org',
        '@type': 'BlogPosting',
        'headline': post.title,
        'description': post_meta_description(post),
        'url': canonical,
        'mainEntityOfPage': {
            '@type': 'WebPage',
            '@id': canonical,
        },
        'image': post_social_image_url(post),
        'datePublished': _iso8601_utc(published),
        'dateModified': _iso8601_utc(post.updated_at),
        'author': {
            '@type': 'Person',
            'name': author_name,
        },
        'inLanguage': 'es-ES',
    }


class Breadcrumb(NamedTuple):
    """Un nivel de la miga de pan: texto visible y URL absoluta."""

    name: str
    url: str


def breadcrumb_list_json_ld(items: Sequence[Breadcrumb]) -> dict[str, Any]:
    """Dict JSON-LD BreadcrumbList a partir de los niveles en orden jerárquico."""
    return {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {
                '@type': 'ListItem',
                'position': position,
                'name': crumb.name,
                'item': crumb.url,
            }
            for position, crumb in enumerate(items, start=1)
        ],
    }


def blog_canonical_url(page: int) -> str:
    """URL canónica absoluta de una página de /blog: /blog en la 1, /blog?page=N en las demás.

    Cada página paginada se declara canónica de sí misma (recomendación de
    Google: no usar la primera página como canonical de toda la serie).
    """
    if page > 1:
        return absolute_url(url_for('main.blog', page=page))
    return site_listing_og_url()


def blog_breadcrumb_json_ld(page: int) -> dict[str, Any]:
    """BreadcrumbList del listado /blog; añade 'Página N' como último nivel si page > 1."""
    items = [Breadcrumb('Inicio', site_listing_og_url())]
    if page > 1:
        items.append(Breadcrumb(f'Página {page}', blog_canonical_url(page)))
    return breadcrumb_list_json_ld(items)


def tag_canonical_url(slug: str, page: int) -> str:
    """URL canónica absoluta de una página de /etiqueta/<slug>."""
    if page > 1:
        return absolute_url(url_for('main.tag_posts', slug=slug, page=page))
    return absolute_url(url_for('main.tag_posts', slug=slug))


def tag_breadcrumb_json_ld(name: str, slug: str, page: int) -> dict[str, Any]:
    """BreadcrumbList de una etiqueta: Inicio > etiqueta (> Página N)."""
    items = [
        Breadcrumb('Inicio', site_listing_og_url()),
        Breadcrumb(name, tag_canonical_url(slug, 1)),
    ]
    if page > 1:
        items.append(Breadcrumb(f'Página {page}', tag_canonical_url(slug, page)))
    return breadcrumb_list_json_ld(items)


def post_breadcrumb_json_ld(post: Post) -> dict[str, Any]:
    """BreadcrumbList del detalle de post: Inicio > título del post."""
    canonical = absolute_url(url_for('main.post_detail', slug=post.slug))
    return breadcrumb_list_json_ld([
        Breadcrumb('Inicio', site_listing_og_url()),
        Breadcrumb(post.title, canonical),
    ])


def site_listing_json_ld() -> dict[str, Any]:
    """Dict JSON-LD @graph WebSite + CollectionPage para listado /blog."""
    listing_url = site_listing_og_url()
    website_id = f'{listing_url}#website'
    webpage_id = f'{listing_url}#webpage'
    title = site_meta_title()
    description = site_meta_description()
    image = default_og_image_url()
    return {
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebSite',
                '@id': website_id,
                'url': listing_url,
                'name': title,
                'description': description,
                'image': image,
                'inLanguage': 'es-ES',
            },
            {
                '@type': 'CollectionPage',
                '@id': webpage_id,
                'url': listing_url,
                'name': title,
                'description': description,
                'inLanguage': 'es-ES',
                'isPartOf': {'@id': website_id},
            },
        ],
    }
