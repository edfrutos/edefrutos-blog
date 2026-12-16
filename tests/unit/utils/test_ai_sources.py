"""Tests de utils/ai/sources.py: URL de referencia, redirecciones y extracción de texto (GEN-06)."""

from __future__ import annotations

import pytest

from utils.ai.sources import (
    MAX_REDIRECTS,
    SOURCE_TEXT_MAX,
    SourceError,
    extract_html_text,
    fetch_source_page,
)
from utils.destinations.fake import FakeHttpClient
from utils.destinations.http import HttpRequestError, HttpResponse
from utils.destinations.net import UnsafeURLError, validate_page_url

URL = 'https://docs.example.com/guia?v=2'
LONG = 'Texto del artículo con suficiente contenido para ser el principal. ' * 5


def _html(body: str, head: str = '') -> bytes:
    return f'<html><head>{head}</head><body>{body}</body></html>'.encode()


def _page(body: bytes, content_type: str = 'text/html; charset=utf-8', status: int = 200,
          **headers: str) -> HttpResponse:
    return HttpResponse(status=status, body=body, headers={'content-type': content_type, **headers})


def _client(url: str, response: HttpResponse | HttpRequestError) -> FakeHttpClient:
    http = FakeHttpClient()
    http.add('GET', url, response)
    return http


# ── validate_page_url ────────────────────────────────────────────────────────

def test_page_url_keeps_query_and_drops_fragment() -> None:
    assert validate_page_url(' https://Docs.Example.com/guia?v=2#seccion ') == URL
    assert validate_page_url('https://example.com') == 'https://example.com/'


@pytest.mark.parametrize('url', [
    'http://example.com/', 'ftp://example.com/', 'https://localhost/x', 'https://10.0.0.1/',
    'https://127.0.0.1/', 'https://intranet/', 'https://wiki.internal/x', 'https://example.com:8443/',
    'https://user:pw@example.com/', '', 'https://[::1]/',
])
def test_page_url_rejects_unsafe(url: str) -> None:
    with pytest.raises(UnsafeURLError):
        validate_page_url(url)


# ── Extracción ───────────────────────────────────────────────────────────────

def test_extract_prefers_article_and_skips_chrome() -> None:
    html = (
        '<header><nav>Menú Inicio</nav>Logo</header><script>var x = "oculto";</script>'
        '<main><article><header><h1>Título &laquo;real&raquo;</h1></header>'
        f'<p>{LONG}</p><ul><li>uno</li><li>dos</ul><aside>Publicidad</aside></article></main>'
        '<footer>Pie de página</footer>'
    )
    title, text = extract_html_text(f'<html><head><title>Sitio</title></head><body>{html}</body></html>')
    assert title == 'Título «real»'
    for missing in ('Menú', 'Logo', 'oculto', 'Publicidad', 'Pie de página', 'Sitio'):
        assert missing not in text
    assert '# Título «real»' in text and 'Texto del artículo' in text
    assert '- uno' in text and '- dos' in text


def test_extract_falls_back_to_body_when_article_is_tiny() -> None:
    _, text = extract_html_text(f'<body><article>Corto</article><div>{LONG}</div></body>')
    assert 'Corto' in text and 'Texto del artículo' in text


def test_fetch_drops_empty_headings_and_items() -> None:
    body = _html(f'<h4></h4><h2> </h2><ul><li></li></ul><p>{LONG}</p>')
    text = fetch_source_page(_client(URL, _page(body)), URL).text
    assert '#' not in text and '-' not in text.split('\n')


def test_extract_title_prefers_og_title() -> None:
    title, _ = extract_html_text('<head><title>A</title><meta property="og:title" content="B"></head><body><h1>C</h1></body>')
    assert title == 'B'


# ── Descarga ─────────────────────────────────────────────────────────────────

def test_fetch_html_page() -> None:
    http = _client(URL, _page(_html(f'<article><h1>Guía</h1><p>{LONG}</p></article>')))
    page = fetch_source_page(http, URL + '#x')
    assert (page.url, page.title, page.truncated) == (URL, 'Guía', False)
    assert page.text.startswith('# Guía') and 'Texto del artículo' in page.text
    assert 'text/html' in http.requests[0].headers['Accept']


def test_fetch_follows_relative_redirect() -> None:
    http = FakeHttpClient()
    http.add('GET', URL, _page(b'', status=301, location='/nueva'))
    http.add('GET', 'https://docs.example.com/nueva', _page(_html(f'<p>{LONG}</p>')))
    assert fetch_source_page(http, URL).url == 'https://docs.example.com/nueva'


def test_fetch_rejects_redirect_to_internal_host() -> None:
    http = _client(URL, _page(b'', status=302, location='https://192.168.1.10/admin'))
    with pytest.raises(SourceError, match='redirección no es segura'):
        fetch_source_page(http, URL)
    assert len(http.requests) == 1


def test_fetch_stops_after_too_many_redirects() -> None:
    http = FakeHttpClient()
    for i in range(MAX_REDIRECTS + 2):
        http.add('GET', f'https://a.example.com/{i}', _page(b'', status=302, location=f'/{i + 1}'))
    with pytest.raises(SourceError, match='demasiadas redirecciones'):
        fetch_source_page(http, 'https://a.example.com/0')
    assert len(http.requests) == MAX_REDIRECTS + 1


@pytest.mark.parametrize(('status', 'fragment'), [
    (404, 'no existe'), (410, 'no existe'), (403, 'requiere acceso'), (401, 'requiere acceso'),
    (429, 'limitando'), (503, 'error'), (418, 'HTTP 418'),
])
def test_fetch_http_errors(status: int, fragment: str) -> None:
    with pytest.raises(SourceError, match=fragment):
        fetch_source_page(_client(URL, _page(b'x', status=status)), URL)


def test_fetch_network_error_is_explained() -> None:
    http = _client(URL, HttpRequestError('timeout', 'El sitio no ha respondido a tiempo.'))
    with pytest.raises(SourceError, match='no ha respondido a tiempo'):
        fetch_source_page(http, URL)


def test_fetch_rejects_unsafe_url_without_request() -> None:
    http = FakeHttpClient()
    with pytest.raises(SourceError, match='https'):
        fetch_source_page(http, 'http://example.com/')
    assert http.requests == []


def test_fetch_rejects_binary_content() -> None:
    with pytest.raises(SourceError, match='PDF'):
        fetch_source_page(_client(URL, _page(b'%PDF-1.7', 'application/pdf')), URL)


def test_fetch_page_without_text_suggests_pasting() -> None:
    body = _html('<div id="app"></div><script>render()</script>')
    with pytest.raises(SourceError, match='Contexto'):
        fetch_source_page(_client(URL, _page(body)), URL)


def test_fetch_decodes_declared_charsets() -> None:
    latin = _html('<p>Canción de año</p>').decode().encode('iso-8859-1')
    assert 'Canción de año' in fetch_source_page(_client(URL, _page(latin, 'text/html; charset=ISO-8859-1')), URL).text
    meta = _html('<p>Canción</p>', head='<meta charset="windows-1252">').decode().encode('cp1252')
    assert 'Canción' in fetch_source_page(_client(URL, _page(meta, 'text/html')), URL).text


def test_fetch_plain_text_and_truncation() -> None:
    body = ('línea de notas\n' * 5000).encode()
    page = fetch_source_page(_client(URL, _page(body, 'text/plain')), URL)
    assert page.truncated and len(page.text) <= SOURCE_TEXT_MAX
    assert page.title == ''
