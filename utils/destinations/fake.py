"""Cliente HTTP simulado para tests: respuestas grabadas por método y URL, sin red."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass

from utils.destinations.http import HttpRequestError, HttpResponse


@dataclass(frozen=True)
class RecordedRequest:
    method: str
    url: str
    headers: Mapping[str, str]
    body: bytes | None


class FakeHttpClient:
    """Devuelve la respuesta registrada para (método, URL); 404 si no hay ninguna."""

    def __init__(self) -> None:
        self.requests: list[RecordedRequest] = []
        self._routes: dict[tuple[str, str], HttpResponse | HttpRequestError] = {}

    def add(self, method: str, url: str, response: HttpResponse | HttpRequestError) -> None:
        self._routes[(method.upper(), url)] = response

    def add_json(self, method: str, url: str, data: object, status: int = 200) -> None:
        body = json.dumps(data).encode('utf-8')
        self.add(method, url, HttpResponse(status=status, body=body, headers={'content-type': 'application/json'}))

    def request(
        self,
        method: str,
        url: str,
        *,
        headers: Mapping[str, str] | None = None,
        body: bytes | None = None,
    ) -> HttpResponse:
        self.requests.append(RecordedRequest(method.upper(), url, dict(headers or {}), body))
        result = self._routes.get((method.upper(), url))
        if isinstance(result, HttpRequestError):
            raise result
        if result is None:
            return HttpResponse(status=404, body=b'<html>Not found</html>')
        return result


def wordpress_site(base_url: str, *, user: Mapping[str, object] | None = None) -> FakeHttpClient:
    """Sitio WordPress sano: índice con wp/v2 y usuario con permiso para crear y publicar."""
    client = FakeHttpClient()
    client.add_json('GET', f'{base_url}/wp-json/', {
        'name': 'Sitio de prueba',
        'namespaces': ['oembed/1.0', 'wp/v2'],
        'authentication': {'application-passwords': {'endpoints': {}}},
    })
    client.add_json('GET', f'{base_url}/wp-json/wp/v2/users/me?context=edit', dict(user or {
        'id': 1, 'name': 'Editora', 'slug': 'editora',
        'capabilities': {'edit_posts': True, 'publish_posts': True},
    }))
    return client
