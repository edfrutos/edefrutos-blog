# Requirements: Flask Blog CMS

**Defined:** 2026-12-06
**Milestone:** v2.2 — Contenido asistido por IA y envío a sitios externos
**Core Value:** Código que inspire confianza — type-safe, predecible, fácil de extender

## Decisiones de producto (2026-12-06)

| Pregunta | Decisión |
|---|---|
| Papel de la IA | Generar borradores completos **y** asistir dentro del editor |
| Destino del trabajo | Sitios externos (WordPress en su dominio/subdominio), configurables desde el admin |
| Envío | Siempre con revisión humana: la IA nunca publica ni envía por su cuenta |
| Proveedor de IA | Configurable; implementación por defecto: API de Anthropic |

## v2.2 Requirements

### Capa de IA (AI)

- [x] **AI-01**: Interfaz `AIProvider` en `utils/ai/` (tipada, Pyright strict) con dos operaciones: texto largo en streaming (borradores, reescrituras) y respuesta estructurada validada (título, meta description, etiquetas). Las vistas solo dependen de la interfaz.
- [x] **AI-02**: Implementación por defecto `AnthropicProvider` con el SDK oficial `anthropic` (Python). Modelo por defecto `claude-opus-5-5`; `effort` explícito (`medium` por defecto, configurable); streaming para texto largo; salida estructurada validada con Pydantic (`output_config.format`; `parse()` descartado, ver 43-RESEARCH §1.5); `stop_reason` comprobado (`refusal`, `max_tokens`) antes de usar el contenido; errores del SDK traducidos a errores propios con mensaje para el admin.
- [x] **AI-03**: Configuración por entorno: `AI_PROVIDER` (`anthropic` | `none`), `AI_MODEL`, `AI_EFFORT`, `ANTHROPIC_API_KEY`. Con `AI_PROVIDER=none` o sin clave, la app arranca igual y las acciones de IA aparecen desactivadas con explicación. `/health` informa si la IA está configurada, sin exponer la clave.
- [x] **AI-04**: `FakeProvider` determinista para tests: ningún test (unit, integración, E2E, CI) llama a la API real ni gasta dinero.
- [x] **AI-05**: Registro estructurado (structlog) de cada llamada: operación, modelo, tokens de entrada/salida, duración, `request_id` del proveedor y del blog. Nunca se registra el contenido completo ni la clave.

### Generación y asistencia (GEN)

- [x] **GEN-01**: Desde el admin, "Nueva entrada con IA": tema + instrucciones opcionales (tono, extensión, público) → borrador Markdown que se ve generarse en streaming y se guarda como entrada **no publicada**.
- [x] **GEN-02**: En el editor EasyMDE, acciones sobre la selección o el texto completo: reescribir, resumir, corregir. El resultado se muestra como propuesta para aceptar o descartar; nunca sustituye el texto sin confirmación.
- [x] **GEN-03**: "Proponer metadatos": título, meta description (≤ 160 caracteres, misma regla que `truncate_meta_description`) y etiquetas, como sugerencias editables en el formulario.
- [x] **GEN-04**: Las entradas guardan si son "generadas" o "asistidas" por IA (columna nueva + migración Alembic), visible en el listado del admin.
- [x] **GEN-06**: "Nueva entrada con IA" a partir de un prompt con directrices, una URL de referencia (leída con protección SSRF) o un contexto pegado, combinables; el material se trata como datos y las directrices mandan.
- [x] **GEN-05**: Solo administradores pueden usar la IA; límite de peticiones por usuario (reutilizando `utils/rate_limit`) y CSRF en todas las acciones.

### Destinos externos (DEST)

- [x] **DEST-01**: Modelo `Destination` (migración Alembic): nombre, URL base del sitio (dominio o subdominio), tipo (`wordpress`), usuario, credencial, estado por defecto en el destino (`draft` | `publish`), activo/inactivo y proveedor/modelo de IA opcionales que sustituyen a los globales.
- [x] **DEST-02**: Credenciales cifradas en la base de datos con una clave de entorno (`DESTINATION_SECRET_KEY`); nunca se muestran de vuelta en el formulario, en logs ni en exportaciones.
- [x] **DEST-03**: CRUD de destinos en el admin con botón "Probar conexión" (autenticación contra el destino, sin crear contenido).
- [x] **DEST-04**: Solo URLs `https://` y hosts públicos: se rechazan `localhost`, IPs privadas y esquemas no HTTP (protección SSRF), con timeouts cortos en todas las peticiones salientes.

### Envío revisado (SEND)

- [x] **SEND-01**: Desde una entrada revisada, "Enviar a…" un destino activo; la acción la lanza siempre un administrador.
- [x] **SEND-02**: WordPress: crea la entrada vía REST API con el HTML ya renderizado (mismo pipeline Markdown que el blog), título, extracto y etiquetas; las imágenes se suben a la biblioteca del destino o se envían con URL absoluta (decisión en la fase).
- [x] **SEND-03**: Registro de envíos por entrada y destino: fecha, estado (ok/error), ID y URL remota, mensaje de error. Reenviar actualiza la entrada remota en lugar de duplicarla.
- [x] **SEND-04**: Errores del destino (401, 403, 404, timeouts, 5xx) se muestran con un mensaje accionable y no bloquean el CMS.

## Out of Scope

| Feature | Reason |
|---------|--------|
| Envío o publicación automática sin revisión | Decisión de producto: siempre revisión humana |
| Segundo proveedor de IA implementado | v2.2 deja la interfaz y la config; otro proveedor se añade cuando haga falta |
| Multisitio (este blog en varios dominios) | Se eligió destinos externos |
| Webhook genérico / otros CMS | Primero WordPress; la abstracción de destino permite añadirlos después |
| Generación de imágenes con IA | Fuera de alcance; las imágenes siguen el pipeline actual |
| Programar envíos / envíos masivos | Requiere cola de trabajos; reevaluar tras v2.2 |
| Agentes con herramientas (búsqueda web, etc.) | Una llamada por acción basta para borradores y metadatos |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| AI-01, AI-02, AI-03, AI-04, AI-05 | Phase 43 | Complete |
| GEN-01, GEN-04, GEN-05 | Phase 44 | Complete |
| GEN-02, GEN-03 | Phase 45 | Complete |
| GEN-06 | Phase 48 | Complete |
| DEST-01, DEST-02, DEST-03, DEST-04 | Phase 46 | Complete |
| SEND-01, SEND-02, SEND-03, SEND-04 | Phase 47 | Complete |

**Coverage:**
- v2.2 requirements: 18 total
- Mapped to phases: 18
- Unmapped: 0 ✓

---
*Requirements defined: 2026-12-06*
