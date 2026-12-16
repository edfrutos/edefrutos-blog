"""Validación de URLs de destino y resolución a IPs públicas (protección SSRF, DEST-04).

Reglas:
- solo ``https://``, sin usuario/contraseña en la URL, sin query ni fragmento;
- puerto por defecto (443) o ninguno;
- el host no puede ser ``localhost``, un nombre sin dominio ni un sufijo interno;
- todas las IPs a las que resuelve deben ser públicas (``ipaddress.is_global``).

La conexión se hace después contra la IP ya comprobada (``utils.destinations.http``),
así que un cambio de DNS entre la comprobación y la petición no lleva a una IP interna.
"""

from __future__ import annotations

import ipaddress
import socket
from collections.abc import Callable
from urllib.parse import urlsplit

Resolver = Callable[[str], list[str]]

_BLOCKED_SUFFIXES = ('.localhost', '.local', '.internal', '.intranet', '.lan', '.home.arpa', '.localdomain')
BASE_URL_MAX = 255
PAGE_URL_MAX = 2000


class UnsafeURLError(ValueError):
    """La URL no es un destino válido o apunta a una red interna."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


def _ip(value: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    try:
        return ipaddress.ip_address(value)
    except ValueError:
        return None


def is_public_ip(value: str) -> bool:
    """True solo para direcciones globales (ni privadas, ni loopback, ni enlace local…)."""
    address = _ip(value)
    if address is None:
        return False
    if isinstance(address, ipaddress.IPv6Address) and address.ipv4_mapped is not None:
        address = address.ipv4_mapped
    return address.is_global and not address.is_multicast


def validate_base_url(raw: str) -> str:
    """Normaliza la URL base del sitio o lanza ``UnsafeURLError`` con el motivo."""
    url = raw.strip()
    if not url:
        raise UnsafeURLError('La URL del sitio es obligatoria.')
    if len(url) > BASE_URL_MAX:
        raise UnsafeURLError(f'La URL no puede superar {BASE_URL_MAX} caracteres.')
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError:
        raise UnsafeURLError('La URL no es válida.') from None

    if parts.scheme.lower() != 'https':
        raise UnsafeURLError('Solo se admiten URLs https:// (la contraseña de aplicación viaja en cada petición).')
    if parts.username is not None or parts.password is not None:
        raise UnsafeURLError('No incluyas usuario ni contraseña en la URL.')
    if parts.query or parts.fragment:
        raise UnsafeURLError('La URL no puede llevar parámetros (?…) ni fragmento (#…).')
    if port not in (None, 443):
        raise UnsafeURLError('Solo se admite el puerto estándar de HTTPS (443).')

    _, netloc = _check_host(parts.hostname)
    path = parts.path.rstrip('/')
    return f'https://{netloc}{path}'


def _check_host(hostname: str | None) -> tuple[str, str]:
    """(host, netloc) normalizados; ``UnsafeURLError`` si el host es interno o no es un dominio."""
    host = (hostname or '').rstrip('.').lower()
    if not host:
        raise UnsafeURLError('La URL no tiene un dominio válido.')
    literal = _ip(host)
    if literal is not None:
        if not is_public_ip(host):
            raise UnsafeURLError('La URL apunta a una dirección IP interna o reservada.')
    elif host == 'localhost' or host.endswith(_BLOCKED_SUFFIXES):
        raise UnsafeURLError('La URL apunta a un nombre de red local.')
    elif '.' not in host:
        raise UnsafeURLError('Usa el dominio completo del sitio (por ejemplo, https://blog.ejemplo.com).')
    netloc = f'[{host}]' if isinstance(literal, ipaddress.IPv6Address) else host
    return host, netloc


def validate_page_url(raw: str, *, max_length: int = PAGE_URL_MAX) -> str:
    """Normaliza la URL de una página pública (admite ``?query``; quita el ``#fragmento``).

    Mismas reglas de host y puerto que ``validate_base_url``; la resolución DNS a IPs
    públicas la hace el cliente HTTP en el momento de conectar.
    """
    url = raw.strip()
    if not url:
        raise UnsafeURLError('La URL es obligatoria.')
    if len(url) > max_length:
        raise UnsafeURLError(f'La URL no puede superar {max_length} caracteres.')
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError:
        raise UnsafeURLError('La URL no es válida.') from None
    if parts.scheme.lower() != 'https':
        raise UnsafeURLError('Solo se admiten URLs https://.')
    if parts.username is not None or parts.password is not None:
        raise UnsafeURLError('No incluyas usuario ni contraseña en la URL.')
    if port not in (None, 443):
        raise UnsafeURLError('Solo se admite el puerto estándar de HTTPS (443).')
    _, netloc = _check_host(parts.hostname)
    query = f'?{parts.query}' if parts.query else ''
    return f'https://{netloc}{parts.path or "/"}{query}'


def system_resolver(host: str) -> list[str]:
    """IPs del host según el sistema (A y AAAA)."""
    infos = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    return list(dict.fromkeys(str(info[4][0]) for info in infos))


def resolve_public_ips(host: str, resolver: Resolver = system_resolver) -> list[str]:
    """IPs públicas del host; lanza ``UnsafeURLError`` si no resuelve o si alguna es interna."""
    if _ip(host) is not None:
        addresses = [host]
    else:
        try:
            addresses = resolver(host)
        except OSError:
            raise UnsafeURLError('No se ha podido resolver el dominio del sitio.') from None
    if not addresses:
        raise UnsafeURLError('No se ha podido resolver el dominio del sitio.')
    if not all(is_public_ip(address) for address in addresses):
        raise UnsafeURLError('El dominio resuelve a una dirección IP interna o reservada.')
    return addresses
