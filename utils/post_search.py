"""Búsqueda y etiquetas de las entradas publicadas.

El filtrado se hace en Python y no con ``LIKE``: SQLite solo ignora mayúsculas en ASCII
y nunca ignora las tildes, y PostgreSQL se comporta de otra forma.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select

from models import db
from models.post import Post

SEARCH_QUERY_MAX = 100

# Destino de enlaces e imágenes Markdown: no es texto que se lea en la entrada
_LINK_TARGET_RE = re.compile(r'\]\([^)]*\)')
_TERM_EDGES = '"\'«»“”‘’.,;:()[]¿?¡!'


@dataclass(frozen=True)
class TagSummary:
    """Etiqueta con entradas publicadas, de la más reciente a la más antigua."""

    slug: str
    name: str
    post_ids: list[int]
    updated_at: datetime


def fold_text(text: str) -> str:
    """Texto sin tildes ni mayúsculas, para comparar."""
    decomposed = unicodedata.normalize('NFD', text.casefold())
    return ''.join(char for char in decomposed if not unicodedata.combining(char))


# ── Buscador ─────────────────────────────────────────────────────────────────

def search_terms(query: str) -> list[str]:
    """Palabras de la búsqueda, normalizadas y sin la puntuación de los extremos."""
    terms = (word.strip(_TERM_EDGES) for word in fold_text(query).split())
    return [term for term in terms if term]


def _term_pattern(term: str) -> re.Pattern[str]:
    """Busca por comienzo de palabra: «ia» encuentra «IA», pero no «guía»."""
    boundary = r'(?<!\w)' if re.match(r'\w', term) else ''
    return re.compile(boundary + re.escape(term))


def search_post_ids(query: str) -> list[int]:
    """Ids de las entradas publicadas que contienen todas las palabras de la búsqueda."""
    patterns = [_term_pattern(term) for term in search_terms(query)]
    if not patterns:
        return []
    rows = db.session.execute(
        select(Post.id, Post.title, Post.summary, Post.tags, Post.content)
        .where(Post.is_published.is_(True))
    ).all()
    found: list[int] = []
    for post_id, title, summary, tags, content in rows:
        body = _LINK_TARGET_RE.sub('] ', content)
        text = fold_text('\n'.join((title, summary or '', tags or '', body)))
        if all(pattern.search(text) for pattern in patterns):
            found.append(post_id)
    return found


# ── Etiquetas ────────────────────────────────────────────────────────────────

def tag_slug(tag: str) -> str:
    """Slug de una etiqueta: «Diseño Web» → ``diseno-web``; «C++» y «C#» no chocan con «C»."""
    text = fold_text(tag).replace('+', ' plus ').replace('#', ' sharp ')
    return re.sub(r'[\W_]+', '-', text).strip('-')


def published_tags() -> dict[str, TagSummary]:
    """Etiquetas de las entradas publicadas por slug; el nombre es el de la más reciente."""
    posts = db.session.scalars(
        select(Post).where(Post.is_published.is_(True)).order_by(Post.published_at.desc())
    ).all()
    result: dict[str, TagSummary] = {}
    for post in posts:
        names = {tag_slug(tag): tag for tag in reversed(post.tag_list)}
        for slug, name in names.items():
            if not slug:
                continue
            known = result.get(slug)
            if known is None:
                result[slug] = TagSummary(slug, name, [post.id], post.updated_at)
            else:
                result[slug] = TagSummary(
                    slug, known.name, [*known.post_ids, post.id],
                    max(known.updated_at, post.updated_at),
                )
    return result
