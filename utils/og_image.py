"""Generación de imágenes Open Graph 1200×630 para meta tags sociales."""
from __future__ import annotations

import io
import os
from typing import TYPE_CHECKING

from flask import current_app, url_for
from PIL import Image, ImageOps
import structlog

logger = structlog.get_logger(__name__)

if TYPE_CHECKING:
    from models.post import Post

OG_WIDTH = 1200
OG_HEIGHT = 630
_OG_JPEG_QUALITY = 85


def _to_rgb(img: Image.Image) -> Image.Image:
    """Convierte modos con alpha o paleta a RGB con fondo blanco."""
    if img.mode in ('RGBA', 'LA', 'P'):
        rgb_img = Image.new('RGB', img.size, (255, 255, 255))
        if img.mode == 'RGBA':
            rgb_img.paste(img, mask=img.split()[-1])
        elif img.mode == 'LA':
            rgb_img.paste(img.convert('RGBA'), mask=img.split()[-1])
        else:
            rgb_img.paste(img.convert('RGBA'))
        return rgb_img
    if img.mode != 'RGB':
        return img.convert('RGB')
    return img


def generate_og_jpeg_bytes(source: bytes) -> bytes:
    """Genera JPEG 1200×630 con center crop cover (ratio Open Graph estándar)."""
    opened = Image.open(io.BytesIO(source))
    img: Image.Image = ImageOps.fit(
        _to_rgb(opened),
        (OG_WIDTH, OG_HEIGHT),
        method=Image.Resampling.LANCZOS,
    )
    output = io.BytesIO()
    img.save(output, format='JPEG', quality=_OG_JPEG_QUALITY, optimize=True)
    return output.getvalue()


def og_companion_relpath(jpg_rel: str) -> str | None:
    """Convierte uploads/foo.jpg en uploads/foo.og.jpg si la ruta es válida."""
    if not jpg_rel.startswith('uploads/') or not jpg_rel.lower().endswith('.jpg'):
        return None
    if jpg_rel.lower().endswith('.og.jpg'):
        return None
    return f'{jpg_rel[:-4]}.og.jpg'


def og_url_for_jpeg(relative_path: str) -> str | None:
    """Devuelve URL pública del companion OG si existe; None si no aplica o falta fichero."""
    companion_rel = og_companion_relpath(relative_path)
    if companion_rel is None:
        return None
    static_root = os.path.join(current_app.root_path, 'static')
    if not os.path.isfile(os.path.join(static_root, companion_rel)):
        return None
    return url_for('static', filename=companion_rel)


def write_og_companion_from_jpeg_bytes(
    jpg_bytes: bytes,
    upload_folder: str,
    og_filename: str,
) -> None:
    """Escribe companion .og.jpg en upload_folder desde bytes JPEG fuente."""
    og_bytes = generate_og_jpeg_bytes(jpg_bytes)
    with open(os.path.join(upload_folder, og_filename), 'wb') as out:
        out.write(og_bytes)


def sync_post_og_image(post: Post) -> None:
    """Genera .og.jpg desde la imagen destacada local del post, si aplica."""
    featured = post.featured_image_url
    if not featured or featured.startswith(('http://', 'https://')):
        return
    if not featured.startswith('/static/uploads/') or not featured.lower().endswith('.jpg'):
        return
    if featured.lower().endswith('.og.jpg'):
        return

    jpg_rel = featured[len('/static/'):]
    static_root = os.path.join(current_app.root_path, 'static')
    jpg_path = os.path.join(static_root, jpg_rel)
    if not os.path.isfile(jpg_path):
        return

    companion_rel = og_companion_relpath(jpg_rel)
    if companion_rel is None:
        return

    try:
        with open(jpg_path, 'rb') as handle:
            jpg_bytes = handle.read()
        og_bytes = generate_og_jpeg_bytes(jpg_bytes)
        with open(os.path.join(static_root, companion_rel), 'wb') as out:
            out.write(og_bytes)
    except OSError as exc:
        logger.warning('og_write_failed', error=str(exc))
