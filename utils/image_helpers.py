"""Utilidades de optimización de imágenes para uploads del CMS."""

import io

from PIL import Image

# Calidades JPEG en orden descendente hasta mínimo 40 (REQ IMG-04)
_JPEG_QUALITY_LADDER = (85, 75, 65, 55, 45, 40)
_MAX_DIMENSION = 1280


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


def optimize_image_bytes_for_upload(raw: bytes, max_bytes: int = 200_000) -> bytes:
    """Redimensiona y comprime bytes de imagen a JPEG optimizado para web."""
    img = Image.open(io.BytesIO(raw))
    img = _to_rgb(img)
    resample = Image.Resampling.LANCZOS
    img.thumbnail((_MAX_DIMENSION, _MAX_DIMENSION), resample)

    best: bytes = b''
    for quality in _JPEG_QUALITY_LADDER:
        output = io.BytesIO()
        img.save(output, format='JPEG', quality=quality, optimize=True)
        best = output.getvalue()
        if len(best) <= max_bytes:
            return best

    return best
