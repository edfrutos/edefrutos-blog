"""Cliente de WordPress (REST API ``/wp-json/wp/v2/``) con Application Passwords.

"Probar conexión" (DEST-03) autentica y lee el usuario, sin crear contenido. Distingue
credenciales inválidas, sitio inaccesible y REST API desactivada.
"""

from __future__ import annotations

import base64
from dataclasses import dataclass
from typing import Literal, cast

from utils.destinations.http import HttpClient, HttpRequestError, HttpResponse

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
