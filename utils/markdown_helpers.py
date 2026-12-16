"""Utilidades para procesar contenido Markdown."""

from __future__ import annotations

import os
import re

import markdown as md_lib

from flask import current_app

from utils.image_helpers import build_responsive_image_html


def extract_first_markdown_image_url(markdown_content: str | None) -> str | None:
    """Extrae la URL de la primera imagen Markdown para IMG-01 (imagen destacada)."""
    if not markdown_content or not markdown_content.strip():
        return None

    match = re.search(r'!\[.*?\]\((.*?)\)', markdown_content)
    if not match:
        return None

    url = match.group(1).strip()
    return url or None


def resolve_public_media_url(url: str | None) -> str | None:
    """Convierte rutas de imagen a URL pública solo si el fichero existe (evita 404)."""
    if not url or not url.strip():
        return None

    raw = url.strip().split('?')[0].split('#')[0]
    if raw.startswith(('http://', 'https://', 'data:')):
        return raw

    static_root = os.path.join(current_app.root_path, 'static')

    if raw.startswith('/static/'):
        rel = raw[len('/static/'):]
        return raw if os.path.isfile(os.path.join(static_root, rel)) else None

    if raw.startswith('/'):
        if raw.startswith('/uploads/'):
            rel = raw.lstrip('/')
            return f'/static/{rel}' if os.path.isfile(os.path.join(static_root, rel)) else None
        rel = raw.lstrip('/')
        return raw if os.path.isfile(os.path.join(static_root, rel)) else None

    normalized = raw.removeprefix('static/')
    candidates = [normalized]
    if '/' not in normalized:
        candidates.extend([
            f'uploads/{normalized}',
            f'uploads/avatars/{normalized}',
        ])
    elif normalized.startswith('uploads/'):
        candidates.append(normalized)

    for rel in candidates:
        if os.path.isfile(os.path.join(static_root, rel)):
            return f'/static/{rel}'
    return None


_IMG_TAG_RE = re.compile(
    r'<img\b(?P<prefix>[^>]*?)src="(?P<src>[^"]+)"(?P<suffix>[^>]*)>',
    re.IGNORECASE,
)


def _img_attrs_from_tag_parts(prefix: str, suffix: str) -> str:
    """Atributos img excepto src, con espacio inicial para concatenar en markup."""
    combined = f'{prefix} {suffix}'.strip().removesuffix('/').strip()
    return f' {combined}' if combined else ''


def rewrite_markdown_image_urls(html: str) -> str:
    """Reescribe src de <img> en HTML renderizado; omite imágenes sin fichero."""
    if not html:
        return html

    def _repl(match: re.Match[str]) -> str:
        resolved = resolve_public_media_url(match.group('src'))
        if not resolved:
            return ''
        img_attrs = _img_attrs_from_tag_parts(match.group('prefix'), match.group('suffix'))
        return build_responsive_image_html(resolved, img_attrs)

    return _IMG_TAG_RE.sub(_repl, html)


MARKDOWN_EXTENSIONS = ['fenced_code', 'tables', 'nl2br', 'attr_list']


def render_post_markdown(text: str | None) -> str:
    """HTML de una entrada: el mismo pipeline para el blog y para los envíos a destinos."""
    html = md_lib.markdown(text or '', extensions=MARKDOWN_EXTENSIONS)
    return rewrite_markdown_image_urls(html)
