"""Cabeceras de seguridad de todas las respuestas."""

from __future__ import annotations

from flask import Flask, Response, request

# Sin script-src/style-src: las plantillas usan scripts en línea y el editor carga EasyMDE de un CDN.
_CONTENT_SECURITY_POLICY = "frame-ancestors 'self'; base-uri 'self'; form-action 'self'; object-src 'none'"
_HEADERS = {
    'Content-Security-Policy': _CONTENT_SECURITY_POLICY,
    'X-Frame-Options': 'SAMEORIGIN',
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'strict-origin-when-cross-origin',
    'Permissions-Policy': 'camera=(), geolocation=(), microphone=()',
}
_HSTS = 'max-age=15552000'  # 180 días, solo este dominio


def init_security_headers(app: Flask) -> None:
    """Añade las cabeceras que la respuesta no traiga ya; HSTS solo por HTTPS."""

    @app.after_request
    def _add_security_headers(response: Response) -> Response:
        for name, value in _HEADERS.items():
            response.headers.setdefault(name, value)
        if request.is_secure:
            response.headers.setdefault('Strict-Transport-Security', _HSTS)
        return response
