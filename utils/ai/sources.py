"""Material de referencia para los borradores con IA: páginas web por URL (GEN-06).

La página se descarga con el cliente HTTP de los destinos (``utils.destinations.http``):
solo https al puerto 443, IPs públicas comprobadas antes de conectar, timeout y tamaño
máximo. Las redirecciones se siguen aquí (como mucho ``MAX_REDIRECTS``) y cada destino
se vuelve a validar. Del HTML se extrae el texto legible del contenido principal.
"""

from __future__ import annotations

import codecs
import re
from dataclasses import dataclass
from html.parser import HTMLParser
from urllib.parse import urljoin

from utils.destinations.http import HttpClient, HttpRequestError, HttpResponse
from utils.destinations.net import UnsafeURLError, validate_page_url

MAX_REDIRECTS = 3
SOURCE_TEXT_MAX = 30_000
SOURCE_TITLE_MAX = 300
_MIN_MAIN_TEXT = 200  # caracteres para preferir <article>/<main> al <body> entero

_REQUEST_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (compatible; edefrutos-blog/1.0; lectura de referencia)',
    'Accept': 'text/html,application/xhtml+xml,text/plain;q=0.9,*/*;q=0.1',
    'Accept-Language': 'es-ES,es;q=0.9,en;q=0.7',
}
_HTML_TYPES = ('text/html', 'application/xhtml+xml')
_TEXT_TYPES = ('text/plain', 'text/markdown')
_REDIRECT_STATUSES = (301, 302, 303, 307, 308)


class SourceError(Exception):
    """No se ha podido usar la URL como referencia; ``message`` es apto para el admin."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


@dataclass(frozen=True)
class SourcePage:
    """Texto ya extraído de una página."""

    url: str
    title: str
    text: str
    truncated: bool = False


# ── Descarga ─────────────────────────────────────────────────────────────────

def fetch_source_page(client: HttpClient, raw_url: str) -> SourcePage:
    """Descarga ``raw_url`` y devuelve su texto; lanza ``SourceError`` con el motivo."""
    try:
        url = validate_page_url(raw_url)
    except UnsafeURLError as exc:
        raise SourceError(f'URL de referencia: {exc.message}') from None

    for _ in range(MAX_REDIRECTS + 1):
        try:
            response = client.request('GET', url, headers=_REQUEST_HEADERS)
        except HttpRequestError as exc:
            raise SourceError(f'URL de referencia: {exc.message}') from None
        if response.status in _REDIRECT_STATUSES:
            url = _next_url(url, response)
            continue
        return _page_from_response(url, response)
    raise SourceError('URL de referencia: demasiadas redirecciones.')


def _next_url(current: str, response: HttpResponse) -> str:
    location = (response.header('location') or '').strip()
    if not location:
        raise SourceError('URL de referencia: el sitio redirige sin indicar adónde.')
    try:
        return validate_page_url(urljoin(current, location))
    except UnsafeURLError as exc:
        raise SourceError(f'URL de referencia: la redirección no es segura ({exc.message})') from None


def _status_error(status: int) -> SourceError:
    if status in (401, 403):
        message = 'la página requiere acceso o no permite lecturas automáticas'
    elif status in (404, 410):
        message = 'la página no existe'
    elif status == 429:
        message = 'el sitio está limitando las peticiones; prueba más tarde'
    elif status >= 500:
        message = 'el sitio ha devuelto un error; prueba más tarde'
    else:
        message = f'respuesta inesperada del sitio (HTTP {status})'
    return SourceError(f'URL de referencia: {message}.')


def _page_from_response(url: str, response: HttpResponse) -> SourcePage:
    if response.status != 200:
        raise _status_error(response.status)
    content_type = (response.header('content-type') or '').lower()
    mime = content_type.split(';', 1)[0].strip()
    if mime in _HTML_TYPES or (not mime and response.body.lstrip()[:1] == b'<'):
        title, text = extract_html_text(_decode(response.body, content_type, html=True))
    elif mime in _TEXT_TYPES:
        title, text = '', _decode(response.body, content_type, html=False)
    else:
        raise SourceError('URL de referencia: no es una página HTML ni de texto (¿un PDF o una imagen?).')

    text = _normalize(text)
    if not text:
        raise SourceError(
            'URL de referencia: no se ha encontrado texto legible '
            '(puede que la página se cargue con JavaScript). Pega el texto en «Contexto».'
        )
    truncated = len(text) > SOURCE_TEXT_MAX
    if truncated:
        text = text[:SOURCE_TEXT_MAX].rstrip()
    return SourcePage(url=url, title=_normalize(title)[:SOURCE_TITLE_MAX], text=text, truncated=truncated)


# ── Decodificación ───────────────────────────────────────────────────────────

_HEADER_CHARSET = re.compile(r'charset\s*=\s*["\']?([\w.:-]+)', re.IGNORECASE)
_META_CHARSET = re.compile(rb'<meta[^>]+charset\s*=\s*["\']?([\w.:-]+)', re.IGNORECASE)


def _known_codec(name: str) -> str | None:
    try:
        return codecs.lookup(name).name
    except LookupError:
        return None


def _decode(body: bytes, content_type: str, *, html: bool) -> str:
    candidates: list[str] = []
    header = _HEADER_CHARSET.search(content_type)
    if header:
        candidates.append(header.group(1))
    if html:
        meta = _META_CHARSET.search(body[:4096])
        if meta:
            candidates.append(meta.group(1).decode('ascii', 'ignore'))
    for name in candidates:
        codec = _known_codec(name)
        if codec:
            return body.decode(codec, errors='replace')
    return body.decode('utf-8', errors='replace')


# ── Extracción de texto ──────────────────────────────────────────────────────

_SKIP_ALWAYS = frozenset({
    'script', 'style', 'noscript', 'template', 'svg', 'canvas', 'iframe', 'object',
    'nav', 'aside', 'form', 'button', 'select', 'dialog',
})
_SKIP_OUTSIDE_CONTENT = frozenset({'header', 'footer'})
_BLOCKS = frozenset({
    'p', 'div', 'section', 'article', 'main', 'br', 'hr', 'pre', 'blockquote', 'figure',
    'figcaption', 'table', 'tr', 'ul', 'ol', 'dl', 'dt', 'dd', 'header', 'footer', 'address',
})
_HEADINGS = {'h1': 1, 'h2': 2, 'h3': 3, 'h4': 4, 'h5': 5, 'h6': 6}
_VOID = frozenset({'br', 'hr', 'img', 'input', 'meta', 'link', 'source', 'wbr', 'area', 'base', 'col', 'embed', 'track'})


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.body: list[str] = []
        self.main: list[str] = []
        self.article: list[str] = []
        self.title = ''
        self.og_title = ''
        self.first_h1: list[str] = []
        self._skip_stack: list[str] = []  # etiquetas abiertas dentro de una zona ignorada
        self._in_title = False
        self._in_h1 = False
        self._main_depth = 0
        self._article_depth = 0

    def _emit(self, text: str) -> None:
        self.body.append(text)
        if self._main_depth:
            self.main.append(text)
        if self._article_depth:
            self.article.append(text)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == 'meta':
            values = dict(attrs)
            if (values.get('property') or values.get('name') or '').lower() == 'og:title':
                self.og_title = values.get('content') or ''
            return
        if self._skip_stack:
            if tag not in _VOID:
                self._skip_stack.append(tag)
            return
        in_content = self._main_depth or self._article_depth
        if tag in _SKIP_ALWAYS or (tag in _SKIP_OUTSIDE_CONTENT and not in_content):
            self._skip_stack.append(tag)
            return
        if tag == 'title':
            self._in_title = True
        elif tag == 'main':
            self._main_depth += 1
        elif tag == 'article':
            self._article_depth += 1
        if tag in _HEADINGS:
            if tag == 'h1' and not self.first_h1:
                self._in_h1 = True
            self._emit('\n\n' + '#' * _HEADINGS[tag] + ' ')
        elif tag == 'li':
            self._emit('\n- ')
        elif tag in _BLOCKS:
            self._emit('\n')

    def handle_endtag(self, tag: str) -> None:
        if self._skip_stack:
            if tag in self._skip_stack:  # cierra también las que quedaron sin cerrar dentro
                while self._skip_stack.pop() != tag:
                    pass
            return
        if tag == 'title':
            self._in_title = False
        elif tag == 'main' and self._main_depth:
            self._main_depth -= 1
        elif tag == 'article' and self._article_depth:
            self._article_depth -= 1
        if tag == 'h1':
            self._in_h1 = False
        if tag in _HEADINGS or tag in _BLOCKS or tag == 'li':
            self._emit('\n')

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
            return
        if self._skip_stack:
            return
        if self._in_h1:
            self.first_h1.append(data)
        self._emit(data)


def extract_html_text(html: str) -> tuple[str, str]:
    """(título, texto) del contenido principal: ``<article>``, si no ``<main>``, si no ``<body>``."""
    parser = _TextExtractor()
    parser.feed(html)
    parser.close()
    text = ''
    for candidate in (parser.article, parser.main, parser.body):
        joined = ''.join(candidate)
        if len(_normalize(joined)) >= _MIN_MAIN_TEXT or candidate is parser.body:
            text = joined
            break
    title = parser.og_title or ''.join(parser.first_h1) or parser.title
    return title, text


_SPACES = re.compile(r'[ \t\f\v ]+')
_BLANK_LINES = re.compile(r'\n{3,}')
_EMPTY_MARKER = re.compile(r'#{1,6}|-')  # encabezado o elemento de lista sin texto


def _normalize(text: str) -> str:
    lines = [_SPACES.sub(' ', line).strip() for line in text.replace('\r', '\n').split('\n')]
    cleaned = '\n'.join(line for line in lines if not _EMPTY_MARKER.fullmatch(line))
    return _BLANK_LINES.sub('\n\n', cleaned).strip()
