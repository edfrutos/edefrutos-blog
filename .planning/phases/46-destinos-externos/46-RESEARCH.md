# Phase 46: Destinos externos — Research

**Fecha:** 2026-12-08
**Requisitos:** DEST-01, DEST-02, DEST-03, DEST-04

## 1. WordPress (documentación oficial vía Context7, developer.wordpress.org/rest-api)

- Application Passwords existen desde WordPress **5.6**; se generan en Usuarios → Perfil y se usan con **Basic Auth sobre HTTPS** (`usuario:contraseña`; los espacios de la contraseña se ignoran).
- Índice `GET /wp-json/` → JSON con `namespaces` (incluye `wp/v2`) y `authentication.application-passwords` si están disponibles.
- `GET /wp-json/wp/v2/users/me?context=edit` (autenticado) → usuario con `capabilities` (`edit_posts`, `publish_posts`). Sin credenciales válidas: 401 (`rest_not_logged_in`, `incorrect_password`…).
- Sin enlaces permanentes, `/wp-json/` da 404 y la API responde en `/?rest_route=/`.

## 2. Decisiones

| Tema | Decisión | Motivo |
|---|---|---|
| Cliente HTTP | `http.client` de la librería estándar tras un protocolo `HttpClient` | Tipado completo en Pyright strict, sin dependencia nueva y permite fijar la IP |
| SSRF | URL: solo `https`, puerto 443, sin credenciales/query/fragmento, sin `localhost`/`.local`/nombres sin dominio, IP literal pública. Conexión: se resuelve el host, **todas** las IPs deben ser `is_global` (IPv4-mapped incluidas) y se conecta a esa IP con SNI y verificación de certificado del nombre | Evita DNS rebinding entre la comprobación y la conexión |
| Redirecciones | No se siguen; un 3xx se informa ("usa la URL final") | Una redirección podría llevar a una red interna |
| Timeouts | 10 s por petición (`DESTINATION_HTTP_TIMEOUT`, máx. 30); respuesta ≤ 2 MiB | Cortos, el admin espera la respuesta |
| Cifrado | Fernet (`cryptography`) con `DESTINATION_SECRET_KEY`; sin clave o mal formada → destinos desactivados con motivo visible y en `/health` | Roadmap; rotación con `MultiFernet` queda fuera de alcance |
| Clave cambiada | El descifrado falla → `credential_unreadable` y se pide volver a introducir la contraseña | No se pierde el destino |
| Credencial nunca expuesta | Campo `password` siempre vacío; en edición, vacío conserva la guardada; `__repr__` sin credencial; logs solo con `destination_id` y código; Sentry filtra `app_password` | DEST-02 |
| "Probar conexión" | Solo GET: índice + `users/me`; resultado guardado (`last_check_*`) | DEST-03, no crea contenido |
| Códigos | `ok`, `invalid_credentials` (401), `forbidden` (403), `missing_capability`, `rest_disabled`, `pretty_permalinks`, `redirect`, `unreachable` (timeout/red/TLS/DNS), `server_error` (5xx), `unexpected` | Criterio 1: distingue credenciales, sitio inaccesible y REST API |
| IA por destino | Columnas `ai_provider` (`anthropic`/`none`/NULL = global) y `ai_model` | DEST-01; se usarán en la fase 47 |
| Vistas | `views/destinations.py` sobre `admin_bp` (`admin.destinations`…) | `views/admin.py` ya es grande |

## 3. Riesgos

| Riesgo | Mitigación |
|---|---|
| Plugins de seguridad que bloquean la REST API | Mensaje 403 accionable |
| Pérdida de la clave | Documentado en DEPLOY.md; el destino pide la contraseña de nuevo |
| Arrancar `app.py` migra la BD de desarrollo | Comportamiento existente (`app = create_app()` al importar); migración aditiva y reversible |
