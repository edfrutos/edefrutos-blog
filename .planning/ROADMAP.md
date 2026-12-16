# Roadmap: Flask Blog CMS

## Milestones

- ✅ **v1.0 Type Safety & UX Enhancements** — Phases 1-3 (shipped 2026-05-20) — [archivo](milestones/v1.0-ROADMAP.md)
- ✅ **v1.1 Testing & Quality Foundation** — Phases 4-6 (shipped 2026-05-20) — [archivo](milestones/v1.1-ROADMAP.md)
- ✅ **v1.2 Type Safety Completion** — Phases 7-9 (shipped 2026-05-20) — [archivo](milestones/v1.2-ROADMAP.md)
- ✅ **v1.3 E2E & Browser Confidence** — Phases 10-12 (shipped 2026-05-21) — [archivo](milestones/v1.3-ROADMAP.md)
- ✅ **v1.4 Production Readiness & Observability** — Phases 13-16 (shipped 2026-05-21) — [archivo](milestones/v1.4-ROADMAP.md)
- ✅ **v1.5 Performance & Media** — Phases 17-19 (shipped 2026-05-22) — [archivo](milestones/v1.5-ROADMAP.md)
- ✅ **v1.6 Production Scale & Media Evolution** — Phases 20-23 (shipped 2026-05-22) — [archivo](milestones/v1.6-ROADMAP.md)
- ✅ **v1.7 SEO & OG Images** — Phases 24-26 (shipped 2026-05-26) — [archivo](milestones/v1.7-ROADMAP.md)
- ✅ **v1.8 SEO Crawlability & Discovery** — Phases 27-29 (shipped 2026-05-26) — [archivo](milestones/v1.8-ROADMAP.md)
- ✅ **v1.9 SEO Structured Data** — Phases 30-31 (shipped 2026-05-28) — [archivo](milestones/v1.9-ROADMAP.md)
- ✅ **v2.0 UI Pro Max** — Phases 32-40 (shipped 2026-05-29) — [archivo](milestones/v2.0-ROADMAP.md)
- ✅ **v2.1 SEO Semantic Enhancements** — Phases 41-42 (shipped 2026-08-14) — [archivo](milestones/v2.1-ROADMAP.md)
- 🚧 **v2.2 Contenido asistido por IA y envío a sitios externos** — Phases 43-47 (en definición 2026-12-06)

## Active Work

**Milestone v2.2 — Contenido asistido por IA y envío a sitios externos**

**Milestone Goal:** El administrador crea o mejora entradas con ayuda de IA (proveedor configurable, Anthropic por defecto), las revisa y las envía a sitios WordPress externos configurados por dominio o subdominio. La IA nunca publica sola; sin clave de IA ni destinos, el blog funciona como hasta ahora.

Requisitos: [REQUIREMENTS.md](REQUIREMENTS.md)

| # | Phase | Goal | Requirements | Status |
|---|-------|------|--------------|--------|
| 43 | Capa de proveedor IA | Interfaz `AIProvider`, `AnthropicProvider`, config y `FakeProvider` para tests | AI-01..05 | Complete (2/2 plans) |
| 44 | Borradores con IA | Nueva entrada generada en streaming y guardada sin publicar | GEN-01, GEN-04, GEN-05 | Complete (2/2) |
| 45 | Asistente en el editor | Reescribir/resumir/corregir y proponer título, meta y etiquetas | GEN-02, GEN-03 | Complete (2/2) |
| 46 | Destinos externos | CRUD de sitios WordPress con credenciales cifradas y prueba de conexión | DEST-01..04 | Complete (1/1) |
| 47 | Envío revisado | Enviar una entrada revisada a un destino, con registro y reenvío | SEND-01..04 | Complete (1/1) |
| 48 | Borrador con contexto | Generar la entrada desde un prompt, una URL o un contexto pegado | GEN-06 | Complete (1/1) |

Orden: 43 → 44 → 45 y 43 → 46 → 47 (46 no depende de la IA; 45 y 46 pueden ir en paralelo).

### Phase 43: Capa de proveedor IA

**Goal:** Una única puerta de entrada a la IA, tipada y testeable, que se pueda desactivar.

**Requirements:** AI-01, AI-02, AI-03, AI-04, AI-05

**Plans:** [43-01](phases/43-capa-proveedor-ia/43-01-PLAN.md) contrato, config, `FakeProvider`, `/health` · [43-02](phases/43-capa-proveedor-ia/43-02-PLAN.md) `AnthropicProvider`, registro, humo opt-in — [investigación](phases/43-capa-proveedor-ia/43-RESEARCH.md)

**Notas técnicas:**
- SDK oficial `anthropic` 2.x (Python ≥ 3.10, usa `httpx2`, envía la versión de API `2026-10-21`, que rechaza `temperature`/`top_p`/`top_k`). Pin `anthropic>=2.17,<3` en `requirements.txt` (verificado en 43-RESEARCH; la serie 1.x quedó superada).
- Modelo por defecto `claude-opus-5-5`. En este modelo el razonamiento (thinking) siempre está activo y el control de coste/latencia es `output_config.effort`, cuyo valor por defecto es `medium`: fijarlo explícitamente desde `AI_EFFORT`.
- Texto largo: `client.messages.stream(...)`; metadatos: salida estructurada (`output_config.format` con el esquema del modelo Pydantic y validación propia tras comprobar `stop_reason`; `parse()` se descartó porque valida dentro de la llamada y oculta los rechazos, ver 43-RESEARCH §1.5). No usar *prefill* (rechazado en los modelos actuales).
- Rechazos: comprobar `stop_reason == "refusal"` (y `stop_details`) antes de leer el contenido. Activar por defecto el *fallback* del servidor (`betas=["server-side-fallback-2026-07-01"]`, `fallbacks="default"`), desactivable por config.
- Timeouts y reintentos del cliente explícitos (`timeout`, `max_retries`); capturar errores tipados del SDK de más específico a más general.

**Success Criteria:**
1. `AI_PROVIDER=none` o sin clave: la app arranca, tests verdes y `/health` lo refleja.
2. Toda la suite usa `FakeProvider`; un test de humo opcional contra la API real queda tras un marcador opt-in (como `postgresql`).
3. Pyright strict sin errores en `utils/ai/`.

### Phase 44: Borradores con IA

**Goal:** Crear una entrada nueva a partir de un tema e instrucciones, viendo el texto generarse.

**Requirements:** GEN-01, GEN-04, GEN-05

**Plans:** [44-01](phases/44-borradores-ia/44-01-PLAN.md) datos, prompt, rutas SSE/sin JS, límite por usuario · [44-02](phases/44-borradores-ia/44-02-PLAN.md) interfaz, panel, Gunicorn gthread, E2E — [investigación](phases/44-borradores-ia/44-RESEARCH.md)

**Decisión cerrada (2026-12-07):** opción (a), Gunicorn `--worker-class gthread --threads 4` + SSE; medido en 44-RESEARCH §1.

**Decisión a cerrar en la fase — streaming frente a Gunicorn:** producción usa Gunicorn con 2 workers *sync* y `--timeout 120`. Un borrador en streaming ocupa un worker durante toda la generación y puede superar 120 s. Opciones: (a) `--worker-class gthread --threads N` y SSE con `X-Accel-Buffering: no` en Nginx (recomendada: cambio pequeño y sin nuevos servicios); (b) generación en segundo plano con sondeo. Actualizar `Dockerfile`, `DEPLOY.md` y `run_flask.sh` según lo elegido.

**Success Criteria:**
1. El borrador se guarda como entrada no publicada y marcado como generado por IA (migración Alembic).
2. Un fallo o rechazo de la IA deja un mensaje claro y no crea entradas vacías.
3. E2E con `FakeProvider`: generar → revisar → publicar en el blog.

### Phase 45: Asistente en el editor

**Goal:** Ayuda puntual de la IA dentro de EasyMDE sin perder nunca el control del texto.

**Requirements:** GEN-02, GEN-03

**Plans:** [45-01](phases/45-asistente-editor/45-01-PLAN.md) prompts, normalización y rutas · [45-02](phases/45-asistente-editor/45-02-PLAN.md) panel en el editor, JS, CSS y E2E — [investigación](phases/45-asistente-editor/45-RESEARCH.md)

**Success Criteria:**
1. Reescribir/resumir/corregir muestran una propuesta con aceptar/descartar; descartar no cambia nada.
2. Título, meta description (≤ 160) y etiquetas llegan como JSON validado y rellenan campos editables.
3. Accesible por teclado y coherente con DESIGN.md (sin estilos inline, JS externo como `admin-export.js`).

### Phase 46: Destinos externos

**Goal:** Configurar desde el admin a qué sitios WordPress se puede enviar contenido.

**Requirements:** DEST-01, DEST-02, DEST-03, DEST-04

**Plans:** [46-01](phases/46-destinos-externos/46-01-PLAN.md) modelo, cifrado, SSRF, CRUD y prueba de conexión — [investigación](phases/46-destinos-externos/46-RESEARCH.md)

**Notas técnicas:** autenticación con *Application Passwords* de WordPress sobre HTTPS y REST API `/wp-json/wp/v2/`; confirmar versión mínima y endpoints en la investigación de la fase. Cifrado simétrico de la credencial (p. ej. Fernet de `cryptography`) con clave de entorno; sin clave, los destinos quedan desactivados.

**Success Criteria:**
1. "Probar conexión" distingue credenciales inválidas, sitio inaccesible y REST API desactivada.
2. La credencial no aparece en HTML, logs ni respuestas JSON (tests que lo comprueban).
3. URLs internas o no HTTPS rechazadas (tests de SSRF).

### Phase 47: Envío revisado

**Goal:** Llevar una entrada revisada a un destino, sabiendo siempre qué se envió y con qué resultado.

**Requirements:** SEND-01, SEND-02, SEND-03, SEND-04

**Plans:** [47-01](phases/47-envio-revisado/47-01-PLAN.md) payload, envío y reenvío, registro, página de envío — [investigación](phases/47-envio-revisado/47-RESEARCH.md)

**Decisión (2026-12-08):** imágenes con URL absoluta al blog (sin subirlas a la biblioteca de medios).

**Success Criteria:**
1. El envío crea la entrada en el estado configurado del destino (borrador por defecto) y guarda ID y URL remotos.
2. Reenviar actualiza la misma entrada remota.
3. Tests con un servidor WordPress simulado (respuestas HTTP grabadas); ninguna petición real en CI.

### Phase 48: Borrador con contexto

**Goal:** Que la IA cree la entrada a partir del material del autor (prompt con directrices, URL de referencia o contexto pegado), siguiendo sus directrices.

**Requirements:** GEN-06

**Plans:** [48-01](phases/48-borrador-con-contexto/48-01-PLAN.md) — [investigación](phases/48-borrador-con-contexto/48-RESEARCH.md)

**Success Criteria:**
1. Basta con un prompt, una URL o un contexto, y se pueden combinar.
2. La URL se lee con protección SSRF y su texto llega al prompt delimitado, como datos.
3. Si la URL falla, mensaje claro y sin llamar a la IA.

<details>
<summary>✅ v2.1 SEO Semantic Enhancements (Phases 41-42) — SHIPPED 2026-08-14</summary>

| # | Phase | Goal | Status | Completed |
|---|-------|------|--------|-----------|
| 41 | hreflang self-referencing | `<link rel="alternate" hreflang="es-ES"\|"x-default">` en rutas públicas indexables | Complete | 2026-08-14 |
| 42 | BreadcrumbList JSON-LD | Breadcrumbs estructurados en post detail y listado `/blog` | Complete | 2026-08-14 |

Artefactos: [milestones/v2.1-ROADMAP.md](milestones/v2.1-ROADMAP.md), [milestones/v2.1-REQUIREMENTS.md](milestones/v2.1-REQUIREMENTS.md)

</details>

<details>
<summary>✅ v2.0 UI Pro Max (Phases 32-40) — SHIPPED 2026-05-29</summary>

| # | Phase | Goal | Status | Completed |
|---|-------|------|--------|-----------|
| 32 | UI foundation | Tokens + macros CSS/Jinja | Complete | 2026-05-28 |
| 33 | Auth templates | 5 pantallas auth sin emojis/inline | Complete | 2026-05-28 |
| 34 | Profile | Perfil unificado product | Complete | 2026-05-28 |
| 35 | Admin dashboard | Stats + quick actions + tabla | Complete | 2026-05-28 |
| 36 | Admin post form | Form + modal imagen CSS | Complete | 2026-05-28 |
| 37 | Admin users | Listado + edición accesible | Complete | 2026-05-28 |
| 38 | Admin export | Export WordPress pulido | Complete | 2026-05-29 |
| 39 | Public polish | Superficies públicas brand | Complete | 2026-05-29 |
| 40 | A11y audit | WCAG 2.2 AA cross-superficies | Complete | 2026-05-29 |

Artefactos: [milestones/v2.0-phases/](milestones/v2.0-phases/)

</details>

---
*Last updated: 2026-12-06 — v2.2 definido (phases 43-47)*
