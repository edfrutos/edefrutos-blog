"""Destinos: SSRF, cliente HTTP, cifrado, formulario y prueba de conexión WordPress (DEST-01..04)."""

from __future__ import annotations

import base64

import pytest
from cryptography.fernet import Fernet

from utils.destinations.crypto import CredentialCipher, CredentialError, load_cipher
from utils.destinations.fake import FakeHttpClient, wordpress_site
from utils.destinations.forms import DestinationData, parse_destination_form
from utils.destinations.http import HttpRequestError, HttpResponse, PinnedHttpClient
from utils.destinations.net import (
    UnsafeURLError,
    is_public_ip,
    resolve_public_ips,
    validate_base_url,
)
from utils.destinations.wordpress import WordPressClient

BASE = 'https://blog.example.com'
SECRET = 'abcd EFGH ijkl MNOP qrst UVWX'


# ── validate_base_url (SSRF) ─────────────────────────────────────────────────

@pytest.mark.parametrize(('raw', 'expected'), [
    ('https://Blog.Example.com/', 'https://blog.example.com'),
    ('  https://example.com/blog/  ', 'https://example.com/blog'),
    ('https://example.com:443', 'https://example.com'),
    ('https://8.8.8.8', 'https://8.8.8.8'),
    ('https://[2001:4860:4860::8888]/wp', 'https://[2001:4860:4860::8888]/wp'),
])
def test_validate_base_url_accepts_public_https(raw: str, expected: str) -> None:
    assert validate_base_url(raw) == expected


@pytest.mark.parametrize(('raw', 'fragment'), [
    ('', 'obligatoria'),
    ('http://example.com', 'https://'),
    ('ftp://example.com', 'https://'),
    ('file:///etc/passwd', 'https://'),
    ('javascript:alert(1)', 'https://'),
    ('https://user:pass@example.com', 'usuario'),
    ('https://example.com/?a=1', 'parámetros'),
    ('https://example.com/#x', 'parámetros'),
    ('https://example.com:8443', 'puerto'),
    ('https://example.com:99999', 'no es válida'),
    ('https://localhost', 'red local'),
    ('https://wp.localhost', 'red local'),
    ('https://nas.local', 'red local'),
    ('https://intranet', 'dominio completo'),
    ('https://127.0.0.1', 'interna'),
    ('https://10.0.0.5', 'interna'),
    ('https://172.16.3.4', 'interna'),
    ('https://192.168.1.10', 'interna'),
    ('https://169.254.169.254', 'interna'),
    ('https://100.64.0.1', 'interna'),
    ('https://0.0.0.0', 'interna'),
    ('https://[::1]', 'interna'),
    ('https://[fd00::1]', 'interna'),
    ('https://[fe80::1]', 'interna'),
    ('https://[::ffff:127.0.0.1]', 'interna'),
    ('https://' + 'a' * 260 + '.com', 'superar'),
])
def test_validate_base_url_rejects_unsafe(raw: str, fragment: str) -> None:
    with pytest.raises(UnsafeURLError) as exc:
        validate_base_url(raw)
    assert fragment in exc.value.message


def test_is_public_ip() -> None:
    assert is_public_ip('93.184.216.34')
    assert not is_public_ip('224.0.0.1')
    assert not is_public_ip('::ffff:10.0.0.1')
    assert not is_public_ip('no-ip')


# ── resolve_public_ips ───────────────────────────────────────────────────────

def test_resolve_public_ips_all_public() -> None:
    assert resolve_public_ips('blog.example.com', lambda _h: ['93.184.216.34']) == ['93.184.216.34']


@pytest.mark.parametrize('addresses', [['10.0.0.1'], ['93.184.216.34', '127.0.0.1'], []])
def test_resolve_public_ips_rejects_internal_or_empty(addresses: list[str]) -> None:
    with pytest.raises(UnsafeURLError):
        resolve_public_ips('blog.example.com', lambda _h: addresses)


def test_resolve_public_ips_dns_failure() -> None:
    def fail(_host: str) -> list[str]:
        raise OSError('NXDOMAIN')

    with pytest.raises(UnsafeURLError, match='resolver'):
        resolve_public_ips('noexiste.example.com', fail)


# ── PinnedHttpClient: nunca conecta a una IP interna ─────────────────────────

@pytest.mark.parametrize('url', [
    'http://blog.example.com/wp-json/',
    'https://blog.example.com:8443/wp-json/',
    'https://127.0.0.1/wp-json/',
])
def test_pinned_client_rejects_unsafe_urls_before_connecting(url: str) -> None:
    client = PinnedHttpClient(resolver=lambda _h: ['93.184.216.34'])
    with pytest.raises(HttpRequestError) as exc:
        client.request('GET', url)
    assert exc.value.kind == 'unsafe'


def test_pinned_client_rejects_dns_to_private_ip(monkeypatch: pytest.MonkeyPatch) -> None:
    import socket

    def no_connect(*_args: object, **_kwargs: object) -> None:
        raise AssertionError('no debe conectar')

    monkeypatch.setattr(socket, 'create_connection', no_connect)
    client = PinnedHttpClient(resolver=lambda _h: ['192.168.1.20'])
    with pytest.raises(HttpRequestError) as exc:
        client.request('GET', 'https://rebind.example.com/wp-json/')
    assert exc.value.kind == 'unsafe'


def test_pinned_client_connects_to_resolved_ip_with_hostname_sni(monkeypatch: pytest.MonkeyPatch) -> None:
    import socket

    seen: list[tuple[str, int]] = []

    def fake_connect(address: tuple[str, int], *_args: object, **_kwargs: object) -> None:
        seen.append(address)
        raise ConnectionRefusedError()

    monkeypatch.setattr(socket, 'create_connection', fake_connect)
    client = PinnedHttpClient(resolver=lambda _h: ['93.184.216.34', '93.184.216.35'])
    with pytest.raises(HttpRequestError) as exc:
        client.request('GET', 'https://blog.example.com/wp-json/')
    assert exc.value.kind == 'network'
    assert seen == [('93.184.216.34', 443), ('93.184.216.35', 443)]


def test_pinned_client_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    import socket

    def slow(*_args: object, **_kwargs: object) -> None:
        raise TimeoutError()

    monkeypatch.setattr(socket, 'create_connection', slow)
    client = PinnedHttpClient(resolver=lambda _h: ['93.184.216.34'])
    with pytest.raises(HttpRequestError) as exc:
        client.request('GET', 'https://blog.example.com/wp-json/')
    assert exc.value.kind == 'timeout'


# ── Cifrado ──────────────────────────────────────────────────────────────────

def test_cipher_roundtrip_and_ciphertext_hides_secret() -> None:
    cipher = CredentialCipher(Fernet.generate_key().decode())
    token = cipher.encrypt(SECRET)
    assert SECRET not in token
    assert cipher.decrypt(token) == SECRET
    assert 'Fernet' not in repr(cipher) and SECRET not in repr(cipher)


def test_cipher_wrong_key_raises_credential_error() -> None:
    token = CredentialCipher(Fernet.generate_key().decode()).encrypt(SECRET)
    with pytest.raises(CredentialError):
        CredentialCipher(Fernet.generate_key().decode()).decrypt(token)


@pytest.mark.parametrize(('raw', 'reason'), [(None, 'missing_key'), ('  ', 'missing_key'), ('corta', 'invalid_key')])
def test_load_cipher_disabled_reasons(raw: object, reason: str) -> None:
    status = load_cipher(raw)
    assert status.cipher is None
    assert status.disabled_reason == reason
    assert status.disabled_message and 'DESTINATION_SECRET_KEY' in status.disabled_message


def test_load_cipher_valid_key() -> None:
    status = load_cipher(Fernet.generate_key().decode())
    assert status.cipher is not None and status.disabled_message is None


# ── Formulario ───────────────────────────────────────────────────────────────

FORM = {
    'name': 'Blog empresa', 'base_url': 'https://Blog.Example.com/', 'username': 'editora',
    'app_password': SECRET, 'default_status': 'draft', 'is_active': 'on',
    'ai_provider': '', 'ai_model': '',
}


def test_parse_destination_form_valid() -> None:
    data = parse_destination_form(FORM, has_saved_password=False)
    assert data == DestinationData(
        name='Blog empresa', base_url='https://blog.example.com', username='editora',
        app_password=SECRET, default_status='draft', is_active=True,
    )


def test_parse_destination_form_edit_keeps_saved_password() -> None:
    data = parse_destination_form({**FORM, 'app_password': '', 'is_active': ''}, has_saved_password=True)
    assert isinstance(data, DestinationData)
    assert data.app_password is None and data.is_active is False


def test_parse_destination_form_errors() -> None:
    errors = parse_destination_form({
        'name': '', 'base_url': 'http://10.0.0.1', 'username': '', 'app_password': '',
        'default_status': 'future', 'ai_provider': 'openai', 'ai_model': 'modelo raro;',
    }, has_saved_password=False)
    assert isinstance(errors, list)
    assert len(errors) == 7
    assert 'Solo se admiten URLs https://' in errors[1]


def test_parse_destination_form_ai_override() -> None:
    data = parse_destination_form({**FORM, 'ai_provider': 'anthropic', 'ai_model': 'claude-sonnet-5-5'},
                                  has_saved_password=False)
    assert isinstance(data, DestinationData)
    assert (data.ai_provider, data.ai_model) == ('anthropic', 'claude-sonnet-5-5')


# ── WordPressClient.check_connection ─────────────────────────────────────────

def _check(http: FakeHttpClient, *, needs_publish: bool = False) -> tuple[str, str]:
    result = WordPressClient(http, BASE, 'editora', SECRET).check_connection(needs_publish=needs_publish)
    return result.code, result.message


def test_check_ok_sends_basic_auth_and_creates_nothing() -> None:
    http = wordpress_site(BASE)
    code, message = _check(http, needs_publish=True)
    assert code == 'ok' and 'Editora' in message
    expected = 'Basic ' + base64.b64encode(f'editora:{SECRET}'.encode()).decode()
    assert {r.headers['Authorization'] for r in http.requests} == {expected}
    assert {r.method for r in http.requests} == {'GET'}


def test_check_invalid_credentials() -> None:
    http = wordpress_site(BASE)
    http.add_json('GET', f'{BASE}/wp-json/wp/v2/users/me?context=edit',
                  {'code': 'incorrect_password', 'message': 'x'}, status=401)
    assert _check(http)[0] == 'invalid_credentials'


def test_check_forbidden() -> None:
    http = wordpress_site(BASE)
    http.add_json('GET', f'{BASE}/wp-json/', {'code': 'rest_forbidden'}, status=403)
    assert _check(http)[0] == 'forbidden'


def test_check_rest_disabled() -> None:
    http = FakeHttpClient()  # todo 404 HTML
    code, message = _check(http)
    assert code == 'rest_disabled' and '/wp-json/' in message


def test_check_rest_without_wp_namespace() -> None:
    http = FakeHttpClient()
    http.add_json('GET', f'{BASE}/wp-json/', {'namespaces': ['oembed/1.0']})
    assert _check(http)[0] == 'rest_disabled'


def test_check_pretty_permalinks_hint() -> None:
    http = FakeHttpClient()
    http.add_json('GET', f'{BASE}/?rest_route=/', {'namespaces': ['wp/v2']})
    code, message = _check(http)
    assert code == 'pretty_permalinks' and 'Enlaces permanentes' in message


@pytest.mark.parametrize('error', [
    HttpRequestError('timeout', 'El sitio no ha respondido a tiempo.'),
    HttpRequestError('network', 'No se ha podido conectar con el sitio.'),
    HttpRequestError('tls', 'El certificado HTTPS del sitio no es válido.'),
])
def test_check_unreachable(error: HttpRequestError) -> None:
    http = FakeHttpClient()
    http.add('GET', f'{BASE}/wp-json/', error)
    code, message = _check(http)
    assert code == 'unreachable' and error.message in message


def test_check_server_error_and_redirect() -> None:
    http = FakeHttpClient()
    http.add('GET', f'{BASE}/wp-json/', HttpResponse(status=503))
    assert _check(http)[0] == 'server_error'
    http.add('GET', f'{BASE}/wp-json/', HttpResponse(status=301, headers={'location': 'https://www.example.com/wp-json/'}))
    code, message = _check(http)
    assert code == 'redirect' and 'https://www.example.com/wp-json/' in message


def test_check_capabilities() -> None:
    subscriber = {'name': 'Lectora', 'capabilities': {'read': True}}
    assert _check(wordpress_site(BASE, user=subscriber))[0] == 'missing_capability'
    contributor = {'name': 'Colaboradora', 'capabilities': {'edit_posts': True}}
    assert _check(wordpress_site(BASE, user=contributor))[0] == 'ok'
    code, message = _check(wordpress_site(BASE, user=contributor), needs_publish=True)
    assert code == 'missing_capability' and 'publicar' in message


def test_check_messages_never_include_secret() -> None:
    for http in (wordpress_site(BASE), FakeHttpClient()):
        assert SECRET not in _check(http)[1]
