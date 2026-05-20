"""Utilidades para procesar contenido Markdown."""

from __future__ import annotations

import re


def extract_first_markdown_image_url(markdown_content: str | None) -> str | None:
    """Extrae la URL de la primera imagen Markdown para IMG-01 (imagen destacada)."""
    if not markdown_content or not markdown_content.strip():
        return None

    match = re.search(r'!\[.*?\]\((.*?)\)', markdown_content)
    if not match:
        return None

    url = match.group(1).strip()
    return url or None
