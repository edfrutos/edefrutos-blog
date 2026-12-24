"""Imagen destacada que acompaña a una entrada al enviarla a un destino."""

from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass

from flask import current_app
from PIL import Image

from models.post import Post

_MIME_BY_FORMAT = {
    'JPEG': ('jpg', 'image/jpeg'),
    'PNG': ('png', 'image/png'),
    'GIF': ('gif', 'image/gif'),
    'WEBP': ('webp', 'image/webp'),
}
MAX_IMAGE_BYTES = 5 * 1024 * 1024


@dataclass(frozen=True)
class FeaturedImage:
    """Imagen lista para subir. ``slug`` depende solo del contenido: identifica el mismo fichero al reenviar."""

    data: bytes
    slug: str
    extension: str
    mime_type: str
    alt_text: str


class FeaturedImageError(Exception):
    """La entrada tiene imagen destacada, pero no se puede enviar (mensaje para el admin)."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


def load_featured_image(post: Post) -> FeaturedImage | None:
    """Imagen destacada de la entrada, o ``None`` si no tiene.

    Solo lee imágenes de verdad dentro de ``static/``: la URL la escribe una persona y no
    debe servir para enviar fuera otros ficheros del servidor.
    """
    url = post.featured_image_url
    if not url:
        return None
    if not url.startswith('/'):
        raise FeaturedImageError(
            'La imagen destacada está en otro sitio web y no se ha enviado; asígnala a mano en el destino.'
        )

    unreadable = FeaturedImageError('No se ha podido leer la imagen destacada; se ha enviado la entrada sin ella.')
    static_root = os.path.realpath(os.path.join(current_app.root_path, 'static'))
    path = os.path.realpath(os.path.join(static_root, url.removeprefix('/static/').lstrip('/')))
    if os.path.commonpath([static_root, path]) != static_root:
        raise unreadable
    try:
        if os.path.getsize(path) > MAX_IMAGE_BYTES:
            raise FeaturedImageError('La imagen destacada supera los 5 MB y no se ha enviado.')
        with Image.open(path) as image:
            image_format = image.format or ''
        with open(path, 'rb') as file:
            data = file.read()
    except (OSError, Image.DecompressionBombError):
        raise unreadable from None
    if image_format not in _MIME_BY_FORMAT:
        raise unreadable
    extension, mime_type = _MIME_BY_FORMAT[image_format]
    return FeaturedImage(
        data=data,
        slug=f'blog-{hashlib.sha256(data).hexdigest()[:24]}',
        extension=extension,
        mime_type=mime_type,
        alt_text=post.title,
    )
