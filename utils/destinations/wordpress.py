"""Cliente de WordPress (REST API ``/wp-json/wp/v2/``) con Application Passwords.

"Probar conexión" (DEST-03) autentica y lee el usuario, sin crear contenido. Distingue
credenciales inválidas, sitio inaccesible y REST API desactivada.
"""

from __future__ import annotations

import base64
import html
import json
import re
from dataclasses import dataclass, field
from typing import Literal, cast
from urllib.parse import quote, urlencode

from utils.destinations.featured_image import FeaturedImage
from utils.destinations.http import HttpClient, HttpRequestError, HttpResponse
from utils.destinations.payload import PostPayload

CheckCode = Literal[
    'ok',
    'invalid_credentials',
    'forbidden',
    'missing_capability',
    'rest_disabled',
    'pretty_permalinks',
    'redirect',
    'unreachable',
    'server_error',
    'unexpected',
]


@dataclass(frozen=True)
class ConnectionCheck:
    """Resultado de "Probar conexión", con un mensaje accionable para el admin."""

    code: CheckCode
    message: str

    @property
    def ok(self) -> bool:
        return self.code == 'ok'


def _basic_auth(username: str, app_password: str) -> str:
    # Las contraseñas de aplicación se muestran con espacios; WordPress los ignora.
    raw = f'{username}:{app_password}'.encode('utf-8')
    return 'Basic ' + base64.b64encode(raw).decode('ascii')


def _as_dict(value: object) -> dict[str, object] | None:
    return cast(dict[str, object], value) if isinstance(value, dict) else None


def _common_failure(response: HttpResponse) -> ConnectionCheck | None:
    status = response.status
    if 300 <= status < 400:
        location = response.header('location') or 'otra dirección'
        return ConnectionCheck(
            'redirect',
            f'El sitio redirige a {location}. Usa como URL del destino la dirección final (con https://).',
        )
    if status == 401:
        return ConnectionCheck(
            'invalid_credentials',
            'Usuario o contraseña de aplicación incorrectos. Genera una contraseña de aplicación en '
            'WordPress (Usuarios → Perfil → Contraseñas de aplicación) y cópiala aquí.',
        )
    if status == 403:
        return ConnectionCheck(
            'forbidden',
            'WordPress ha rechazado el acceso (403). Puede que un plugin de seguridad o el '
            'cortafuegos bloqueen la REST API o las contraseñas de aplicación.',
        )
    if status >= 500:
        return ConnectionCheck(
            'server_error', f'El sitio ha devuelto un error del servidor ({status}). Inténtalo más tarde.'
        )
    return None


SendCode = Literal[
    'ok', 'invalid_credentials', 'forbidden', 'redirect', 'server_error',
    'rejected', 'not_found', 'unreachable', 'unexpected',
]
SendAction = Literal['created', 'updated']

_TAG_RE = re.compile(r'<[^>]+>')
REMOTE_MESSAGE_MAX = 200


@dataclass(frozen=True)
class SendResult:
    """Resultado de enviar una entrada (SEND-02..04)."""

    code: SendCode
    message: str
    action: SendAction | None = None
    remote_id: int | None = None
    remote_url: str | None = None
    remote_status: str | None = None
    warnings: list[str] = field(default_factory=lambda: list[str]())

    @property
    def ok(self) -> bool:
        return self.code == 'ok'


def _remote_message(response: HttpResponse) -> str:
    """Mensaje de error de WordPress, como texto plano y corto (se muestra al admin)."""
    data = _as_dict(response.json())
    message = data.get('message') if data else None
    if not isinstance(message, str):
        return ''
    text = ' '.join(html.unescape(_TAG_RE.sub(' ', message)).split())
    return text[:REMOTE_MESSAGE_MAX]


def _safe_link(value: object) -> str | None:
    if isinstance(value, str) and value.startswith(('https://', 'http://')) and len(value) <= 500:
        return value
    return None


class WordPressClient:
    """Operaciones sobre un sitio WordPress concreto."""

    def __init__(self, http: HttpClient, base_url: str, username: str, app_password: str) -> None:
        self._http = http
        self._base_url = base_url.rstrip('/')
        self._headers = {'Authorization': _basic_auth(username, app_password)}

    def __repr__(self) -> str:
        return f'<WordPressClient {self._base_url}>'

    def _get(self, path: str) -> HttpResponse:
        return self._http.request('GET', f'{self._base_url}{path}', headers=self._headers)

    def _post_json(self, path: str, data: dict[str, object]) -> HttpResponse:
        return self._http.request(
            'POST',
            f'{self._base_url}{path}',
            headers={**self._headers, 'Content-Type': 'application/json; charset=utf-8'},
            body=json.dumps(data, ensure_ascii=False).encode('utf-8'),
        )

    def check_connection(self, *, needs_publish: bool = False) -> ConnectionCheck:
        """Comprueba REST API, credenciales y permisos. No crea ni modifica nada."""
        try:
            index = self._get('/wp-json/')
            failure = _common_failure(index)
            if failure:
                return failure
            namespaces = _as_dict(index.json())
            if index.status != 200 or namespaces is None:
                return self._rest_unavailable()
            names = namespaces.get('namespaces')
            if not isinstance(names, list) or 'wp/v2' not in cast(list[object], names):
                return ConnectionCheck(
                    'rest_disabled',
                    'La REST API responde, pero sin las rutas de WordPress (wp/v2). Revisa los plugins '
                    'que limitan la API.',
                )

            me = self._get('/wp-json/wp/v2/users/me?context=edit')
            failure = _common_failure(me)
            if failure:
                return failure
            user = _as_dict(me.json())
            if me.status != 200 or user is None:
                return ConnectionCheck(
                    'unexpected', f'Respuesta inesperada al leer el usuario ({me.status}).'
                )
            return self._check_capabilities(user, needs_publish=needs_publish)
        except HttpRequestError as exc:
            if exc.kind == 'unsafe':
                return ConnectionCheck('unreachable', exc.message)
            return ConnectionCheck('unreachable', f'{exc.message} Comprueba la URL y que el sitio esté en línea.')

    def _rest_unavailable(self) -> ConnectionCheck:
        """``/wp-json/`` no responde con JSON: o la API está desactivada o faltan los enlaces permanentes."""
        fallback = self._http.request('GET', f'{self._base_url}/?rest_route=/', headers=self._headers)
        data = _as_dict(fallback.json())
        if fallback.status == 200 and data is not None and 'namespaces' in data:
            return ConnectionCheck(
                'pretty_permalinks',
                'La REST API solo responde en ?rest_route=. Activa los enlaces permanentes en '
                'WordPress (Ajustes → Enlaces permanentes, cualquier opción salvo "Simple").',
            )
        return ConnectionCheck(
            'rest_disabled',
            'No se encuentra la REST API de WordPress en /wp-json/. Comprueba que la URL es la del '
            'sitio WordPress y que la API no está desactivada por un plugin.',
        )

    @staticmethod
    def _check_capabilities(user: dict[str, object], *, needs_publish: bool) -> ConnectionCheck:
        name = user.get('name') or user.get('slug') or 'el usuario'
        capabilities = _as_dict(user.get('capabilities')) or {}
        if capabilities.get('edit_posts') is not True:
            return ConnectionCheck(
                'missing_capability',
                f'La conexión funciona, pero {name} no puede crear entradas. Usa un usuario con rol '
                'de Autor, Editor o Administrador.',
            )
        if needs_publish and capabilities.get('publish_posts') is not True:
            return ConnectionCheck(
                'missing_capability',
                f'La conexión funciona, pero {name} no puede publicar y el destino publica por '
                'defecto. Cambia el estado por defecto a borrador o usa otro usuario.',
            )
        return ConnectionCheck('ok', f'Conexión correcta como {name}.')

    # ── Envío de entradas (fase 47) ──────────────────────────────────────────

    def send_post(
        self, payload: PostPayload, *, status: str, remote_id: int | None,
        featured_image: FeaturedImage | None = None, omit_repeated_image: bool = False,
    ) -> SendResult:
        """Crea la entrada remota o, si ya se envió (``remote_id``), la actualiza.

        Al actualizar no se envía ``status``: no se despublica ni publica algo que el
        autor haya cambiado a mano en el destino. Si la entrada remota ya no existe, se
        crea de nuevo y se avisa. Sin ``featured_image`` no se toca la que tenga el destino.
        ``omit_repeated_image`` quita del texto la imagen destacada, solo si ha quedado asignada.
        """
        try:
            warnings: list[str] = []
            tag_ids = self._resolve_tags(payload.tags, warnings)
            data: dict[str, object] = {
                'title': payload.title,
                'content': payload.content_html,
                'excerpt': payload.excerpt,
                'tags': tag_ids,
            }
            if featured_image is not None:
                media_id = self._resolve_media(featured_image, warnings)
                if media_id is not None:
                    data['featured_media'] = media_id
                    if omit_repeated_image and payload.content_without_featured is not None:
                        data['content'] = payload.content_without_featured
            if remote_id is not None:
                response = self._post_json(f'/wp-json/wp/v2/posts/{remote_id}', data)
                if response.status in (404, 410):
                    warnings.append(
                        f'La entrada remota #{remote_id} ya no existía; se ha creado una nueva.'
                    )
                else:
                    return self._send_result(response, 'updated', warnings)
            response = self._post_json('/wp-json/wp/v2/posts', {**data, 'status': status})
            return self._send_result(response, 'created', warnings)
        except HttpRequestError as exc:
            return SendResult('unreachable', f'{exc.message} No se ha enviado nada; inténtalo más tarde.')

    def _send_result(self, response: HttpResponse, action: SendAction, warnings: list[str]) -> SendResult:
        expected = 201 if action == 'created' else 200
        failure = _common_failure(response)
        if failure is not None:
            code = cast(SendCode, failure.code)
            return SendResult(code, failure.message, warnings=warnings)
        body = _as_dict(response.json())
        if response.status == expected and body is not None and isinstance(body.get('id'), int):
            remote_id = cast(int, body['id'])
            remote_status = body.get('status')
            verb = 'creada' if action == 'created' else 'actualizada'
            return SendResult(
                'ok',
                f'Entrada {verb} en el destino (#{remote_id}).',
                action=action,
                remote_id=remote_id,
                remote_url=_safe_link(body.get('link')),
                remote_status=remote_status if isinstance(remote_status, str) else None,
                warnings=warnings,
            )
        if response.status == 400:
            detail = _remote_message(response) or 'datos no válidos'
            return SendResult('rejected', f'WordPress ha rechazado la entrada: {detail}.', warnings=warnings)
        if response.status == 404:
            return SendResult(
                'not_found',
                'No se encuentra la ruta de entradas de la REST API (404). Prueba la conexión del destino.',
                warnings=warnings,
            )
        return SendResult('unexpected', f'Respuesta inesperada del destino ({response.status}).', warnings=warnings)

    def _resolve_media(self, image: FeaturedImage, warnings: list[str]) -> int | None:
        """ID de la imagen en la biblioteca del destino; la sube si no está. Un fallo solo avisa."""
        try:
            media_id = self._find_media(image.slug)
            if media_id is not None:
                return media_id
            query = urlencode({'slug': image.slug, 'title': image.alt_text, 'alt_text': image.alt_text})
            response = self._http.request(
                'POST',
                f'{self._base_url}/wp-json/wp/v2/media?{query}',
                headers={
                    **self._headers,
                    'Content-Type': image.mime_type,
                    'Content-Disposition': f'attachment; filename="{image.slug}.{image.extension}"',
                },
                body=image.data,
            )
        except HttpRequestError as exc:
            warnings.append(f'No se ha podido subir la imagen destacada: {exc.message}')
            return None
        body = _as_dict(response.json())
        if response.status == 201 and body is not None and isinstance(body.get('id'), int):
            return cast(int, body['id'])
        detail = _remote_message(response) or f'respuesta {response.status}'
        warnings.append(f'No se ha podido subir la imagen destacada: {detail.rstrip(".")}.')
        return None

    def _find_media(self, slug: str) -> int | None:
        response = self._get(f'/wp-json/wp/v2/media?slug={slug}')
        items = response.json()
        if response.status != 200 or not isinstance(items, list):
            return None
        for item in cast(list[object], items):
            media = _as_dict(item)
            if media is not None and media.get('slug') == slug and isinstance(media.get('id'), int):
                return cast(int, media['id'])
        return None

    def _resolve_tags(self, names: list[str], warnings: list[str]) -> list[int]:
        """IDs de las etiquetas en el destino; crea las que falten si el usuario puede."""
        ids: list[int] = []
        skipped: list[str] = []
        for name in names:
            tag_id = self._find_tag(name)
            if tag_id is None:
                tag_id = self._create_tag(name)
            if tag_id is None:
                skipped.append(name)
            elif tag_id not in ids:
                ids.append(tag_id)
        if skipped:
            warnings.append(
                'No se han podido asignar estas etiquetas (el usuario no puede crearlas): '
                + ', '.join(skipped) + '.'
            )
        return ids

    def _find_tag(self, name: str) -> int | None:
        response = self._get(f'/wp-json/wp/v2/tags?search={quote(name)}&per_page=100')
        if response.status != 200:
            return None
        items = response.json()
        if not isinstance(items, list):
            return None
        wanted = name.casefold()
        for item in cast(list[object], items):
            tag = _as_dict(item)
            if tag is None:
                continue
            tag_name = tag.get('name')
            tag_id = tag.get('id')
            if isinstance(tag_name, str) and isinstance(tag_id, int) and html.unescape(tag_name).casefold() == wanted:
                return tag_id
        return None

    def _create_tag(self, name: str) -> int | None:
        response = self._post_json('/wp-json/wp/v2/tags', {'name': name})
        body = _as_dict(response.json())
        if body is None:
            return None
        if response.status == 201 and isinstance(body.get('id'), int):
            return cast(int, body['id'])
        # term_exists: la etiqueta existe con otro nombre visible (p. ej. mayúsculas)
        data = _as_dict(body.get('data'))
        if body.get('code') == 'term_exists' and data is not None and isinstance(data.get('term_id'), int):
            return cast(int, data['term_id'])
        return None
