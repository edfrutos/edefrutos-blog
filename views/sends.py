"""Enviar una entrada revisada a un destino (SEND-01..04).

El envío lo lanza siempre un administrador desde la página de envío de la entrada,
confirmando que la ha revisado. Cada intento queda registrado (``PostSend``); reenviar
al mismo destino actualiza la entrada remota en lugar de duplicarla.
"""

from __future__ import annotations

from typing import cast

import structlog
from flask import flash, redirect, render_template, request, url_for
from flask.typing import ResponseReturnValue

from models import db
from models.destination import Destination
from models.post import Post
from models.post_send import SEND_ERROR, SEND_OK, PostSend, last_remote_id
from utils.destinations.app import get_cipher_status, get_http_client
from utils.destinations.crypto import CredentialError
from utils.destinations.featured_image import FeaturedImageError, load_featured_image
from utils.destinations.forms import DEFAULT_STATUSES
from utils.destinations.payload import PostPayload, build_post_payload
from utils.destinations.sync import post_content_hash, send_states
from utils.destinations.wordpress import SendResult, WordPressClient
from views.admin import admin_bp, admin_required, current_admin

logger = structlog.get_logger(__name__)


def _active_destinations() -> list[Destination]:
    return cast(
        list[Destination],
        Destination.query.filter_by(is_active=True).order_by(Destination.name).all(),
    )


def _history(post_id: int) -> list[PostSend]:
    return cast(
        list[PostSend],
        PostSend.query.filter_by(post_id=post_id)
        .order_by(PostSend.created_at.desc(), PostSend.id.desc())
        .limit(50)
        .all(),
    )


def _can_omit_image(post: Post, payload: PostPayload) -> bool:
    """La casilla solo se ofrece si el texto repite una imagen destacada que se puede subir."""
    return payload.content_without_featured is not None and (post.featured_image_url or '').startswith('/')


@admin_bp.route('/post/<int:post_id>/send', methods=['GET'])
@admin_required
def post_send(post_id: int) -> ResponseReturnValue:
    post = cast(Post, Post.query.get_or_404(post_id))
    destinations = _active_destinations()
    remote_ids = {d.id: last_remote_id(post.id, d.id) for d in destinations}
    payload = build_post_payload(post)
    selected = destinations[0] if len(destinations) == 1 else None
    return render_template(
        'admin/post_send.html',
        post=post,
        payload=payload,
        can_omit_image=_can_omit_image(post, payload),
        omit_checked=selected.omit_repeated_image if selected else True,
        send_states={state.destination_id: state for state in send_states([post]).get(post.id, [])},
        destinations=destinations,
        remote_ids=remote_ids,
        history=_history(post.id),
        statuses=DEFAULT_STATUSES,
        disabled_message=get_cipher_status().disabled_message,
    )


def _record(post: Post, destination: Destination, result: SendResult, content_hash: str) -> PostSend:
    message = ' '.join([result.message, *result.warnings])
    send = PostSend(
        post_id=post.id,
        destination_id=destination.id,
        status=SEND_OK if result.ok else SEND_ERROR,
        code=result.code,
        message=message,
        action=result.action,
        remote_id=result.remote_id,
        remote_url=result.remote_url,
        remote_status=result.remote_status,
        sent_by=current_admin().username,
        content_hash=content_hash,
    )
    db.session.add(send)
    db.session.commit()
    return send


@admin_bp.route('/post/<int:post_id>/send', methods=['POST'])
@admin_required
def post_send_submit(post_id: int) -> ResponseReturnValue:
    post = cast(Post, Post.query.get_or_404(post_id))
    back = redirect(url_for('admin.post_send', post_id=post.id))

    status = get_cipher_status()
    if status.cipher is None:
        flash(status.disabled_message or 'Los destinos están desactivados.', 'error')
        return back
    if request.form.get('reviewed') != 'on':
        flash('Confirma que has revisado la entrada antes de enviarla.', 'error')
        return back
    try:
        destination_id = int(request.form.get('destination_id', ''))
    except ValueError:
        flash('Elige un destino.', 'error')
        return back
    destination = db.session.get(Destination, destination_id)
    if destination is None or not destination.is_active:
        flash('Ese destino no existe o está inactivo.', 'error')
        return back

    try:
        app_password = status.cipher.decrypt(destination.credential_encrypted)
    except CredentialError as exc:
        flash(f'{destination.name}: {exc.message}', 'error')
        return back

    featured_image = None
    image_warning: str | None = None
    try:
        featured_image = load_featured_image(post)
    except FeaturedImageError as exc:
        image_warning = exc.message

    payload = build_post_payload(post)
    content_hash = post_content_hash(post)  # antes de enviar: es la versión que sale
    omit_repeated_image = request.form.get('omit_repeated_image') == 'on'
    if _can_omit_image(post, payload):
        destination.omit_repeated_image = omit_repeated_image

    client = WordPressClient(get_http_client(), destination.base_url, destination.username, app_password)
    result = client.send_post(
        payload,
        status=destination.default_status,
        remote_id=last_remote_id(post.id, destination.id),
        featured_image=featured_image,
        omit_repeated_image=omit_repeated_image,
    )
    if result.ok and image_warning:
        result.warnings.append(image_warning)
    send = _record(post, destination, result, content_hash)
    logger.info(
        'post_sent', post_id=post.id, destination_id=destination.id, code=result.code,
        action=result.action, remote_id=result.remote_id,
    )
    flash(f'{destination.name}: {send.message}', 'success' if result.ok else 'error')
    return back
