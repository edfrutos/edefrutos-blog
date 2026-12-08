"""Cliente HTTP saliente para destinos: HTTPS, IP pública fijada, timeouts cortos, sin redirecciones.

Las vistas y el cliente de WordPress dependen del protocolo ``HttpClient``; los tests
usan un cliente simulado y ninguna petición sale a la red.
"""

from __future__ import annotations

import http.client
import json
import socket
import ssl
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Literal, Protocol
from urllib.parse import urlsplit

from utils.destinations.net import Resolver, UnsafeURLError, resolve_public_ips, system_resolver

DEFAULT_TIMEOUT = 10.0
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
USER_AGENT = 'edefrutos-blog-destinations/1.0'

ErrorKind = Literal['timeout', 'network', 'tls', 'unsafe', 'too_large']


@dataclass(frozen=True)
class HttpResponse:
    """Respuesta ya leída (cuerpo limitado a ``MAX_RESPONSE_BYTES``)."""

    status: int
    body: bytes = b''
    headers: Mapping[str, str] = field(default_factory=lambda: dict[str, str]())

    def header(self, name: str) -> str | None:
        return self.headers.get(name.lower())

    def json(self) -> object:
        """Cuerpo como JSON; ``None`` si no es JSON válido."""
        try:
            return json.loads(self.body.decode('utf-8'))
        except (UnicodeDecodeError, ValueError):
            return None


class HttpRequestError(Exception):
    """Fallo antes de tener respuesta: timeout, red, TLS, URL no segura o respuesta enorme."""

    def __init__(self, kind: ErrorKind, message: str) -> None:
        self.kind = kind
        self.message = message
        super().__init__(message)


class HttpClient(Protocol):
    def request(
        self,
        method: str,
        url: str,
        *,
        headers: Mapping[str, str] | None = None,
        body: bytes | None = None,
    ) -> HttpResponse:
        """Hace la petición sin seguir redirecciones."""
        ...


class _PinnedHTTPSConnection(http.client.HTTPSConnection):
    """Conecta a una IP concreta pero valida el certificado y envía SNI con el nombre del host."""

    def __init__(self, host: str, ip: str, *, timeout: float, context: ssl.SSLContext) -> None:
        super().__init__(host, 443, timeout=timeout, context=context)
        self._pinned_ip = ip
        self._tls_context = context

    def connect(self) -> None:
        sock = socket.create_connection((self._pinned_ip, 443), self.timeout)
        self.sock = self._tls_context.wrap_socket(sock, server_hostname=self.host)


class PinnedHttpClient:
    """Implementación real con ``http.client``."""

    def __init__(
        self,
        *,
        timeout: float = DEFAULT_TIMEOUT,
        resolver: Resolver = system_resolver,
        context: ssl.SSLContext | None = None,
    ) -> None:
        self._timeout = timeout
        self._resolver = resolver
        self._context = context or ssl.create_default_context()

    def request(
        self,
        method: str,
        url: str,
        *,
        headers: Mapping[str, str] | None = None,
        body: bytes | None = None,
    ) -> HttpResponse:
        parts = urlsplit(url)
        host = parts.hostname
        if parts.scheme != 'https' or not host or parts.port not in (None, 443):
            raise HttpRequestError('unsafe', 'Solo se admiten peticiones https:// al puerto 443.')
        try:
            addresses = resolve_public_ips(host, self._resolver)
        except UnsafeURLError as exc:
            raise HttpRequestError('unsafe', exc.message) from None

        target = parts.path or '/'
        if parts.query:
            target = f'{target}?{parts.query}'
        all_headers = {'User-Agent': USER_AGENT, 'Accept': 'application/json', **(headers or {})}

        last_error: OSError | None = None
        for ip in addresses:
            connection = _PinnedHTTPSConnection(host, ip, timeout=self._timeout, context=self._context)
            try:
                connection.request(method, target, body=body, headers=all_headers)
                response = connection.getresponse()
                data = response.read(MAX_RESPONSE_BYTES + 1)
                if len(data) > MAX_RESPONSE_BYTES:
                    raise HttpRequestError('too_large', 'La respuesta del sitio es demasiado grande.')
                return HttpResponse(
                    status=response.status,
                    body=data,
                    headers={key.lower(): value for key, value in response.getheaders()},
                )
            except TimeoutError:
                raise HttpRequestError('timeout', 'El sitio no ha respondido a tiempo.') from None
            except ssl.SSLError:
                raise HttpRequestError('tls', 'El certificado HTTPS del sitio no es válido.') from None
            except (OSError, http.client.HTTPException) as exc:
                last_error = exc if isinstance(exc, OSError) else OSError(str(exc))
            finally:
                connection.close()
        raise HttpRequestError('network', 'No se ha podido conectar con el sitio.') from last_error
