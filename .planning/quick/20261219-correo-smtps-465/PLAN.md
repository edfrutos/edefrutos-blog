---
slug: correo-smtps-465
date: 2026-12-19
---

# Correo por SMTPS (465) con el buzón admin@efjdev.com

El Postfix del servidor Plesk solo escucha en 25 y 465 (SMTPS); no hay 587.
`MAIL_USE_SSL` estaba fijado a `False` en `config/config.py`, así que la app
no podía usar el 465.

## Tareas
1. `Config.MAIL_USE_SSL` se lee de la variable `MAIL_USE_SSL` (por defecto false).
2. La sonda SMTP de `/health/email` usa `SMTP_SSL` cuando `MAIL_USE_SSL` y
   STARTTLS solo si `MAIL_USE_TLS`; informa `use_ssl`.
3. Documentar la variante SMTPS en `.env.example`.
4. Tests unitarios (`tests/unit/test_mail_ssl.py`).
