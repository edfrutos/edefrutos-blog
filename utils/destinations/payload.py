"""Contenido que se envía a un destino a partir de una entrada del blog (SEND-02).

El HTML sale del mismo pipeline que el blog (``render_post_markdown``). Las imágenes y
enlaces internos del texto se envían con URL absoluta al blog; a la biblioteca de medios
del destino solo se sube la imagen destacada (``featured_image.py``).
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from models.post import Post
from utils.markdown_helpers import render_post_markdown
from utils.seo_helpers import plain_text_from_markdown, truncate_meta_description
from utils.url_helpers import absolute_url

_RELATIVE_ATTR_RE = re.compile(r'\b(?P<attr>src|srcset|href)="(?P<url>/(?!/)[^"]*)"', re.IGNORECASE)

_IMAGE_RE = re.compile(r'<picture\b[^>]*>.*?</picture>|<img\b[^>]*>', re.IGNORECASE | re.DOTALL)
_IMG_SRC_RE = re.compile(r'<img\b[^>]*?\ssrc="([^"]+)"', re.IGNORECASE)
_PARAGRAPH_START_RE = re.compile(r'<p\b[^>]*>\s*$', re.IGNORECASE)
_PARAGRAPH_END_RE = re.compile(r'\s*</p>\s*', re.IGNORECASE)
_LEADING_BREAK_RE = re.compile(r'\s*<br\s*/?>\s*', re.IGNORECASE)


@dataclass(frozen=True)
class PostPayload:
    title: str
    content_html: str
    excerpt: str
    tags: list[str]
    # El mismo HTML sin la imagen destacada; None si el texto no la repite
    content_without_featured: str | None = None


def absolutize_urls(html: str, make_absolute: Callable[[str], str]) -> str:
    """Convierte ``src``/``srcset``/``href`` que empiezan por "/" en URLs absolutas."""
    def _repl(match: re.Match[str]) -> str:
        return f'{match.group("attr")}="{make_absolute(match.group("url"))}"'

    return _RELATIVE_ATTR_RE.sub(_repl, html)


def remove_featured_image(html: str, featured_url: str | None) -> str | None:
    """HTML sin su primera imagen si es la destacada; ``None`` si no lo es o lleva un enlace."""
    image = _IMAGE_RE.search(html)
    if image is None or not featured_url:
        return None
    src = _IMG_SRC_RE.search(image.group())
    if src is None or src.group(1) != featured_url:
        return None
    before, after = html[:image.start()], html[image.end():]
    if before.count('<a ') > before.count('</a>'):
        return None
    paragraph = _PARAGRAPH_START_RE.search(before)
    if paragraph is not None:
        closing = _PARAGRAPH_END_RE.match(after)
        if closing is not None:
            return before[:paragraph.start()] + after[closing.end():]
        line_break = _LEADING_BREAK_RE.match(after)
        if line_break is not None:
            after = after[line_break.end():]
    return before + after


def build_post_payload(post: Post) -> PostPayload:
    """Título, HTML con URLs absolutas, extracto (≤ 160) y etiquetas de la entrada."""
    html = render_post_markdown(post.content)
    without_featured = remove_featured_image(html, post.featured_image_url)
    summary = (post.summary or '').strip()
    excerpt = truncate_meta_description(summary or plain_text_from_markdown(post.content))
    return PostPayload(
        title=post.title,
        content_html=absolutize_urls(html, absolute_url),
        excerpt=excerpt,
        tags=post.tag_list,
        content_without_featured=(
            absolutize_urls(without_featured, absolute_url) if without_featured is not None else None
        ),
    )
