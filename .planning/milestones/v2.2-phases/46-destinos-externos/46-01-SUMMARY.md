---
phase: 46-destinos-externos
plan: 01
status: complete
completed: 2026-12-08
---

# 46-01 — Destinos externos

- `utils/destinations/` (Pyright strict): `net.py` (validación de URL y resolución a IPs públicas), `http.py` (`HttpClient` y `PinnedHttpClient`: IP fijada con SNI, sin redirecciones, timeout 10 s, respuesta ≤ 2 MiB), `crypto.py` (Fernet, `load_cipher` sin lanzar), `forms.py`, `wordpress.py` (`WordPressClient.check_connection`), `fake.py` (`FakeHttpClient`, `wordpress_site`) y `app.py` (`init_destinations`, `get_http_client`/`set_http_client`, estado para `/health`).
- `models/destination.py` + migración `h46destinations01` (tabla `destinations`).
- `views/destinations.py` sobre `admin_bp`: listado, alta, edición (contraseña vacía = conservar; cambiar URL, usuario o contraseña borra la última prueba), probar conexión (guarda `last_check_*`) y borrado. Plantillas `admin/destinations.html` y `admin/destination_form.html`; enlace "Destinos" en la navegación del admin.
- `/health` → `destinations: {configured, reason}`; Sentry filtra `app_password`, `password`, `password2` y `csrf_token`.
- Dependencia nueva: `cryptography>=43`. Variables: `DESTINATION_SECRET_KEY`, `DESTINATION_HTTP_TIMEOUT`.
- Tests: unit 65 + 2 (Sentry), integración 25 + 1 (migración), E2E 1.
