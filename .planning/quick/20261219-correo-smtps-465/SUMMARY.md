---
slug: correo-smtps-465
status: complete
date: 2026-12-19
---

# Resumen

- `config/config.py`: `MAIL_USE_SSL` desde el entorno (`true`/`1`/`on`).
- `utils/mail.py`: la sonda SMTP sigue el mismo orden que Flask-Mail (SSL
  implícito primero; si no, SMTP con STARTTLS opcional) y verifica el
  certificado con `ssl.create_default_context()`. Antes, `MAIL_USE_TLS=false`
  implicaba SMTPS; ahora lo decide `MAIL_USE_SSL`.
- `.env.example`: ejemplo para buzón propio en el 465.
- Tests: `tests/unit/test_mail_ssl.py` (9 casos). Suite completa: 564 passed.

## Comprobado en el servidor
`mail.efjdev.com:465` responde Postfix con AUTH PLAIN/LOGIN y certificado
válido para `efjdev.com`, `mail.efjdev.com` (caduca 2027-03-16).

## Configuración de producción (la pone el usuario)
`MAIL_SERVER=mail.efjdev.com`, `MAIL_PORT=465`, `MAIL_USE_SSL=true`,
`MAIL_USE_TLS=false`, `MAIL_USERNAME=admin@efjdev.com`, `MAIL_PASSWORD=…`,
`MAIL_DEFAULT_SENDER=admin@efjdev.com`, `ADMIN_EMAIL=admin@efjdev.com`.
