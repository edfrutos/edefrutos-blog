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


@dataclass(frozen=True)
class PostPayload:
    title: str
    content_html: str
    excerpt: str
    tags: list[str]


def absolutize_urls(html: str, make_absolute: Callable[[str], str]) -> str:
    """Convierte ``src``/``srcset``/``href`` que empiezan por "/" en URLs absolutas."""
    def _repl(match: re.Match[str]) -> str:
        return f'{match.group("attr")}="{make_absolute(match.group("url"))}"'

    return _RELATIVE_ATTR_RE.sub(_repl, html)


def build_post_payload(post: Post) -> PostPayload:
    """Título, HTML con URLs absolutas, extracto (≤ 160) y etiquetas de la entrada."""
    html = absolutize_urls(render_post_markdown(post.content), absolute_url)
    summary = (post.summary or '').strip()
    excerpt = truncate_meta_description(summary or plain_text_from_markdown(post.content))
    return PostPayload(title=post.title, content_html=html, excerpt=excerpt, tags=post.tag_list)
