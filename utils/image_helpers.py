"""Utilidades de optimización de imágenes para uploads del CMS."""

from __future__ import annotations

import io
import os
from dataclasses import dataclass

from flask import current_app, url_for
from PIL import Image, features

# Calidades en orden descendente hasta mínimo 40 (REQ IMG-04) — formato-agnóstica
_QUALITY_LADDER = (85, 75, 65, 55, 45, 40)
_MAX_DIMENSION = 1280


@dataclass(frozen=True, slots=True)
class OptimizedImageVariants:
    """Bytes JPEG, WebP y AVIF opcional optimizados desde la misma fuente."""

    jpeg: bytes
    webp: bytes
    avif: bytes | None = None


def _avif_codec_available() -> bool:
    """True si Pillow puede codificar AVIF en este entorno."""
    return bool(features.check('avif'))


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


def _encode_under_budget(
    img: Image.Image,
    *,
    fmt: str,
    max_bytes: int,
    quality_ladder: tuple[int, ...],
    extra_save_kwargs: dict[str, object] | None = None,
) -> bytes:
    """Comprime una imagen bajo presupuesto de bytes usando escalera de calidad."""
    extra = extra_save_kwargs or {}
    best: bytes = b''
    for quality in quality_ladder:
        output = io.BytesIO()
        img.save(output, format=fmt, quality=quality, **extra)
        best = output.getvalue()
        if len(best) <= max_bytes:
            return best
    return best


def _encode_avif_optional(img: Image.Image, max_bytes: int) -> bytes | None:
    """Codifica AVIF si el codec está disponible; None en fallo o sin soporte."""
    if not _avif_codec_available():
        return None
    try:
        return _encode_under_budget(
            img,
            fmt='AVIF',
            max_bytes=max_bytes,
            quality_ladder=_QUALITY_LADDER,
            extra_save_kwargs={'speed': 6},
        )
    except Exception:
        return None


def optimize_image_variants_for_upload(
    raw: bytes,
    max_bytes: int = 200_000,
) -> OptimizedImageVariants:
    """Redimensiona y comprime a JPEG + WebP (+ AVIF opcional) optimizados para web."""
    img = Image.open(io.BytesIO(raw))
    img = _to_rgb(img)
    img.thumbnail((_MAX_DIMENSION, _MAX_DIMENSION), Image.Resampling.LANCZOS)

    jpeg = _encode_under_budget(
        img,
        fmt='JPEG',
        max_bytes=max_bytes,
        quality_ladder=_QUALITY_LADDER,
        extra_save_kwargs={'optimize': True},
    )
    webp = _encode_under_budget(
        img,
        fmt='WEBP',
        max_bytes=max_bytes,
        quality_ladder=_QUALITY_LADDER,
        extra_save_kwargs={'method': 4},
    )
    avif = _encode_avif_optional(img, max_bytes)
    return OptimizedImageVariants(jpeg=jpeg, webp=webp, avif=avif)


def optimize_image_bytes_for_upload(raw: bytes, max_bytes: int = 200_000) -> bytes:
    """Retrocompat: solo bytes JPEG."""
    return optimize_image_variants_for_upload(raw, max_bytes=max_bytes).jpeg


def _companion_url_for_jpeg(relative_path: str, extension: str) -> str | None:
    """URL pública del companion si existe (extension sin punto, p. ej. webp/avif)."""
    if not relative_path.startswith('uploads/') or not relative_path.lower().endswith('.jpg'):
        return None
    companion_rel = f'{relative_path[:-4]}.{extension}'
    static_root = os.path.join(current_app.root_path, 'static')
    if not os.path.isfile(os.path.join(static_root, companion_rel)):
        return None
    return url_for('static', filename=companion_rel)


def webp_url_for_jpeg(relative_path: str) -> str | None:
    """Devuelve URL pública del companion WebP si existe; None si no aplica o falta fichero."""
    return _companion_url_for_jpeg(relative_path, 'webp')


def avif_url_for_jpeg(relative_path: str) -> str | None:
    """Devuelve URL pública del companion AVIF si existe; None si no aplica o falta fichero."""
    return _companion_url_for_jpeg(relative_path, 'avif')


def public_url_to_uploads_relative(public_url: str) -> str | None:
    """Convierte URL pública /static/uploads/*.jpg a ruta relativa uploads/*.jpg."""
    if not public_url.startswith('/static/uploads/') or not public_url.lower().endswith('.jpg'):
        return None
    return public_url[len('/static/'):]


def build_responsive_image_html(resolved_jpeg_url: str, img_attrs: str) -> str:
    """Emite markup picture (AVIF/WebP) o img JPEG según companions y tipo de URL."""
    if resolved_jpeg_url.startswith(('http://', 'https://', 'data:')):
        return f'<img{img_attrs} src="{resolved_jpeg_url}">'
    rel = public_url_to_uploads_relative(resolved_jpeg_url)
    avif = avif_url_for_jpeg(rel) if rel else None
    webp = webp_url_for_jpeg(rel) if rel else None
    if avif or webp:
        parts = ['<picture>']
        if avif:
            parts.append(f'<source type="image/avif" srcset="{avif}">')
        if webp:
            parts.append(f'<source type="image/webp" srcset="{webp}">')
        parts.append(f'<img{img_attrs} src="{resolved_jpeg_url}">')
        parts.append('</picture>')
        return ''.join(parts)
    return f'<img{img_attrs} src="{resolved_jpeg_url}">'


def avif_codec_available() -> bool:
    """API pública para comprobar soporte AVIF (tests y diagnóstico)."""
    return _avif_codec_available()
