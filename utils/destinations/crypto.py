"""Cifrado de las credenciales de los destinos con Fernet (DEST-02).

La clave sale de ``DESTINATION_SECRET_KEY`` (``Fernet.generate_key()``). Sin clave, o
con una clave mal formada, los destinos quedan desactivados: el blog arranca igual.
"""

from __future__ import annotations

from dataclasses import dataclass

from cryptography.fernet import Fernet, InvalidToken

DISABLED_MESSAGES: dict[str, str] = {
    'missing_key': (
        'Los destinos están desactivados: falta DESTINATION_SECRET_KEY. Genera una con '
        '`python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`.'
    ),
    'invalid_key': (
        'Los destinos están desactivados: DESTINATION_SECRET_KEY no es una clave Fernet válida '
        '(32 bytes en base64 URL-safe).'
    ),
}


class CredentialError(Exception):
    """La credencial guardada no se puede descifrar (clave cambiada o dato dañado)."""

    message = (
        'No se puede leer la contraseña de aplicación guardada (¿ha cambiado '
        'DESTINATION_SECRET_KEY?). Vuelve a introducirla.'
    )


class CredentialCipher:
    """Cifra y descifra credenciales. Nunca registra ni expone el texto en claro."""

    def __init__(self, key: str) -> None:
        self._fernet = Fernet(key.encode('ascii'))

    def encrypt(self, plaintext: str) -> str:
        return self._fernet.encrypt(plaintext.encode('utf-8')).decode('ascii')

    def decrypt(self, token: str) -> str:
        try:
            return self._fernet.decrypt(token.encode('ascii')).decode('utf-8')
        except (InvalidToken, UnicodeError, ValueError):
            raise CredentialError() from None

    def __repr__(self) -> str:
        return '<CredentialCipher>'


@dataclass(frozen=True)
class CipherStatus:
    """Resultado de cargar la clave: el cifrador o el motivo de la desactivación."""

    cipher: CredentialCipher | None
    disabled_reason: str | None

    @property
    def disabled_message(self) -> str | None:
        if self.disabled_reason is None:
            return None
        return DISABLED_MESSAGES.get(self.disabled_reason, 'Los destinos están desactivados.')


def load_cipher(raw_key: object) -> CipherStatus:
    """Valida la clave de entorno sin lanzar nunca."""
    key = str(raw_key).strip() if raw_key is not None else ''
    if not key:
        return CipherStatus(None, 'missing_key')
    try:
        return CipherStatus(CredentialCipher(key), None)
    except (ValueError, UnicodeError):
        return CipherStatus(None, 'invalid_key')
