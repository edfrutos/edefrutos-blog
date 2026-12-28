"""Qué destinos se han quedado atrás respecto a la entrada del blog."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from sqlalchemy import select

from models import db
from models.destination import Destination
from models.post import Post
from models.post_send import SEND_OK, PostSend

# 'maybe': envío anterior a la 2.10.0, sin huella; solo se puede comparar la fecha
Changes = Literal['none', 'maybe', 'yes']


@dataclass(frozen=True)
class SendState:
    """Último envío correcto de una entrada a un destino activo."""

    destination_id: int
    destination_name: str
    sent_at: datetime
    changes: Changes


def post_content_hash(post: Post) -> str:
    """Huella de lo que se envía. No incluye visitas, estado ni fechas."""
    fields = [post.title, post.content, post.summary or '', post.tag_list, post.featured_image_url or '']
    return hashlib.sha256(json.dumps(fields, ensure_ascii=False).encode('utf-8')).hexdigest()


def _changes(post: Post, send: PostSend, current_hash: str) -> Changes:
    if send.content_hash is not None:
        return 'none' if send.content_hash == current_hash else 'yes'
    edited_after = post.updated_at.replace(tzinfo=None) > send.created_at.replace(tzinfo=None)
    return 'maybe' if edited_after else 'none'


def send_states(posts: Sequence[Post]) -> dict[int, list[SendState]]:
    """Por id de entrada, sus destinos activos con el estado del último envío correcto."""
    if not posts:
        return {}
    rows = db.session.execute(
        select(PostSend, Destination.name)
        .join(Destination, PostSend.destination_id == Destination.id)
        .where(
            PostSend.post_id.in_([post.id for post in posts]),
            PostSend.status == SEND_OK,
            PostSend.remote_id.is_not(None),
            Destination.is_active.is_(True),
        )
        .order_by(PostSend.created_at, PostSend.id)
    ).all()
    latest: dict[int, dict[int, tuple[PostSend, str]]] = {}
    for send, name in rows:
        latest.setdefault(send.post_id, {})[send.destination_id] = (send, name)

    result: dict[int, list[SendState]] = {}
    for post in posts:
        sends = latest.get(post.id)
        if not sends:
            continue
        current_hash = post_content_hash(post)
        result[post.id] = sorted(
            (
                SendState(destination_id, name, send.created_at, _changes(post, send, current_hash))
                for destination_id, (send, name) in sends.items()
            ),
            key=lambda state: state.destination_name.casefold(),
        )
    return result


def outdated_message(states: Sequence[SendState]) -> str | None:
    """«Hay cambios sin enviar a A y B.»; ``None`` si todos los destinos están al día."""
    def names(changes: Changes) -> str:
        items = [state.destination_name for state in states if state.changes == changes]
        return ' y '.join(filter(None, [', '.join(items[:-1]), *items[-1:]]))

    sure, maybe = names('yes'), names('maybe')
    parts = [
        f'Hay cambios sin enviar a {sure}.' if sure else '',
        f'Puede que haya cambios sin enviar a {maybe}.' if maybe else '',
    ]
    return ' '.join(part for part in parts if part) or None
