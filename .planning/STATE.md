---
gsd_state_version: 1.0
milestone: v2.2
milestone_name: Contenido asistido por IA y envío a sitios externos
status: milestone_complete
last_updated: "2026-12-31T00:00:00Z"
last_activity: 2026-12-31 — 2.13.0 (entradas relacionadas) desplegada; parte pública comprobada
progress:
  total_phases: 0
  completed_phases: 6
  total_plans: 9
  completed_plans: 9
  percent: 0
---

# Project State

**Last updated:** 2026-12-31 — entradas relacionadas (2.13.0) en producción

## Project Reference

See: `.planning/PROJECT.md` (updated 2026-08-14)

**Core value:** Código que inspire confianza — type-safe, predecible, fácil de extender

**Current focus:** ninguno; siguiente milestone sin definir

## Current Position

Milestone: **v2.2 Contenido asistido por IA y envío a sitios externos** — archivado 2026-12-20 ([archivo](milestones/v2.2-ROADMAP.md))
Producción: 2.13.0, imagen `edefrutos/publicablog:cc3fbde`, desplegada el 2026-12-31; `/health` y parte pública comprobados; «Sigue leyendo» aún no se ve porque las dos entradas publicadas no comparten etiquetas (vuelta atrás: `edefrutos/publicablog:25563d8`, 2.12.0, sin tocar la base de datos). 2.12.0 desplegada el 2026-12-30; `/health` y parte pública comprobados, y una entrada programada real se publicó sola (confirmado por el usuario) (vuelta atrás: `edefrutos/publicablog:8642151`, 2.11.0, deshaciendo antes la migración; ver «Volver de 2.12.0 a 2.11.0» en `DEPLOY.md`). 2.11.0 desplegada el 2026-12-28; parte pública comprobada, y el blog conserva el nombre «EdeFrutos Blog» (vuelta atrás: `edefrutos/edefrutos-blog:98f2517`, 2.10.0, que solo está en el repositorio de imágenes antiguo, deshaciendo antes la migración; ver «Volver de 2.11.0 a 2.10.0» en `DEPLOY.md`). El panel de la 2.11.0 y los avisos y la casilla de la 2.10.0, confirmados por el usuario. En la 2.9.0, comprobada el 2026-12-28: buscador sin distinguir tildes, páginas por etiqueta, sitemap y RSS válido con ETag. En la 2.8.1, comprobada el 2026-12-27: `/health` público sin detalles, páginas técnicas tras el login, API sin datos de cuenta, cabeceras presentes y una visita ya no cambia la fecha de modificación. En la 2.8.0, comprobada el 2026-12-26, la imagen destacada llega a Redactor y sale una sola vez; vista previa, «Salir», «Nuevo usuario» y «Crear blog con IA» probados por el usuario. Primer envío real a un destino el 2026-12-24 (`redactor.efjdev.com`, WordPress)
Next: desplegar la 2.14.0 (registro público cerrado; sin migración ni variables nuevas). Idea aplazada hasta que alguien más vaya a escribir: papel de «autor», con permiso solo sobre sus entradas. `publicablog.com` en marcha desde el 2027-01-01: Cloudflare Pages publica `landing/` con cada cambio que llega a `main`, y `hola@publicablog.com` se recibe por Cloudflare Email Routing, que solo reenvía (recepción confirmada por el usuario). No borrar `edefrutos/edefrutos-blog` de Docker Hub (guarda las versiones anteriores). Licencia MIT y programa gratis, con instalación o adaptación bajo presupuesto (decisión del usuario, 2027-01-01). Marca «PublicaBlog»: el usuario buscó el nombre el 2027-01-01 y no encontró nada registrado; sin solicitar. Copias: desde el 2026-12-27, en un bucket de S3, con la base de datos y las imágenes (confirmado por el usuario)

```
Progress: v2.2 [6/6 phases] ✅ archivado
```

## Accumulated Context

- v2.2 fase 48: borrador con contexto (`utils/ai/sources.py`, `validate_page_url`). En el sandbox, el proxy sustituye cualquier clave de `api.anthropic.com`: arrancar el servidor con `api.anthropic.com` en `NO_PROXY`
- v2.2 fase 47: envío a WordPress (`views/sends.py`, `utils/destinations/payload.py`, `WordPressClient.send_post`, `models/post_send.py`). HTML con `render_post_markdown()` (también lo usa el filtro Jinja) y URLs absolutas; reenvío por `last_remote_id` (último envío correcto) sin enviar `status`
- v2.2 fase 46: destinos WordPress (`models/destination.py`, `utils/destinations/`, `views/destinations.py` sobre `admin_bp`). Peticiones salientes solo por `get_http_client()` (`PinnedHttpClient`: https:443, IP pública fijada, sin redirecciones; tests con `FakeHttpClient`/`wordpress_site` vía `set_http_client`). Credencial Fernet con `DESTINATION_SECRET_KEY` (sin clave → desactivados); `WordPressClient` es la base para el envío de la fase 47
- v2.2 fase 45: asistente del editor (`utils/ai/assist.py`; rutas `admin.post_ai_assist` SSE y `admin.post_ai_metadata` JSON; `static/js/admin-ai-assist.js` sobre `window.postEditor`). Las propuestas nunca se guardan en servidor; aceptar marca `ai_assisted=1` → `ai_assistance='assisted'` si era `None`. El límite `scope='ai'` es común a borradores y asistente
- v2.2 fase 43: capa de IA en `utils/ai/` (contrato `AIProvider`, `AnthropicProvider` con SDK `anthropic` 2.x, `FakeProvider`, `get_ai_provider()`, estado en `/health`, evento `ai.call`). Salida estructurada con `output_config.format` + validación propia (no `parse()`). Tests sin red; humo real con `-m anthropic_live`
- v2.1: hreflang self-referencing (macro `canonical_links()` en `templates/macros/seo.html`, usada por `blog.html`/`post_detail.html`/`contact.html`, coherente con `canonical`; desde 2026-12-05 cada `/blog?page=N` es canónica de sí misma) + `BreadcrumbList` JSON-LD (`utils/seo_helpers.py`: `breadcrumb_list_json_ld`/`blog_breadcrumb_json_ld`/`post_breadcrumb_json_ld`) en post detail y listado; 183 tests unitarios (+39 desde v2.0)
- v2.0: UI unificado (admin/auth/public), DESIGN.md + Impeccable, WCAG 2.2 AA audit (fases 32–40)
- v1.9: JSON-LD BlogPosting + WebSite @graph vía `utils/seo_helpers.py`
- `utils/url_helpers.py:absolute_url()` disponible para URLs absolutas
- Rutas públicas indexables: `/blog` (+ paginación), `/post/<slug>`, `/contacto` (`/` solo redirige 302 a `/blog`, sin HTML propio)
- `app.css` monolito con tokens, secciones Admin/Auth/Public; macros Jinja compartidas
- E2E Playwright: job CI existe; local requiere `playwright install chromium`
- Backlog SEO original queda vacío (SEO-08/09 cerrados en v2.1)

## Quick Tasks Completed

| Fecha | Slug | Descripción |
|---|---|---|
| 2026-12-05 | [seed-admin-entorno-explicito](quick/20261205-seed-admin-entorno-explicito/) | `admin123` solo con `FLASK_ENV` development/testing explícito (Docker sin `FLASK_ENV` ya no lo siembra) |
| 2026-12-05 | [seed-admin-sin-password-en-log](quick/20261205-seed-admin-sin-password-en-log/) | Sin `ADMIN_SEED_PASSWORD` fuera de dev/testing no se crea admin; ninguna contraseña en el log |
| 2026-12-05 | [blog-canonical-paginado](quick/20261205-blog-canonical-paginado/) | Canonical y hreflang propios en `/blog?page=N`, alineados con BreadcrumbList |
| 2026-12-05 | [docker-produccion](quick/20261205-docker-produccion/) | `FLASK_ENV=production` en la imagen, `/app/instance` escribible y Alembic ya no silencia los loggers de la app |
| 2026-12-05 | [avisos-leves-revision](quick/20261205-avisos-leves-revision/) | Macro `canonical_links`, flash de email veraz, borrados imagen sin uso y `app_simple.py`/`app_complex.py` |
| 2026-12-06 | [ci-ejecutar-en-main](quick/20261206-ci-ejecutar-en-main/) | Tests y Type Checking también en push a `main`; los tres workflows con `workflow_dispatch` |
| 2026-12-06 | [scripts-arranque-imagen](quick/20261206-scripts-arranque-imagen/) | `run_flask.sh`/`start.sh` arrancan `edefrutos/edefrutos-blog` en modo development con volumen y espera a `/health` |
| 2026-12-06 | [leeme-blog](quick/20261206-leeme-blog/) | `LEEME.md` reescrito como guía rápida del blog (antes documentaba TaskFlow) |
| 2026-12-06 | [docs-testing-estado](quick/20261206-docs-testing-estado/) | `TESTING.md` reescrito con pytest real; `PROJECT.md` y CI documentados al día |
| 2026-12-06 | [e2e-cache-playwright](quick/20261206-e2e-cache-playwright/) | Caché de Playwright por versión, `--only-shell` y apt solo cuando hace falta |
| 2026-12-06 | [breadcrumb-namedtuple](quick/20261206-breadcrumb-namedtuple/) | `Breadcrumb(NamedTuple)` en `utils/seo_helpers.py` |
| 2026-12-06 | [template-globals-sin-wrappers](quick/20261206-template-globals-sin-wrappers/) | Template globals registrados con `add_template_global`, sin wrappers `_template_*` |
| 2026-12-17 | [logs-info-tras-migraciones](quick/20261217-logs-info-tras-migraciones/) | Las migraciones del arranque ya no dejan la raíz en WARN: vuelven `ai.call` y el resto de eventos INFO |
| 2026-12-18 | [429-borrador-sin-js](quick/20261218-429-borrador-sin-js/) | Sin JS, superar el límite de IA vuelve al formulario con lo escrito y el mensaje del límite de IA (antes, la página 429 del contacto) |
| 2026-12-18 | [dockerfile-expose-5000](quick/20261218-dockerfile-expose-5000/) | `EXPOSE 5000` (el puerto de Gunicorn), para que Plesk proponga el mapeo correcto |
| 2026-12-18 | [arranque-gunicorn-bd-vacia](quick/20261218-arranque-gunicorn-bd-vacia/) | Con la BD vacía los 2 workers creaban el admin a la vez y Gunicorn se apagaba: `--preload`, siembra tolerante y `.dockerignore` sin venv ni cachés |
| 2026-12-19 | [dockerignore-env-secretos](quick/20261219-dockerignore-env-secretos/) | `.env.production` viajaba en la imagen publicada en Docker Hub: `.dockerignore` excluye ahora `.env*` |
| 2026-12-19 | [correo-smtps-465](quick/20261219-correo-smtps-465/) | `MAIL_USE_SSL` configurable para enviar por SMTPS (465) desde el buzón admin@efjdev.com del Plesk |
| 2026-12-20 | [cierre-huecos-v22](quick/20261220-cierre-huecos-v22/) | IP real tras el proxy, enlaces de correo con `SITE_URL`, 1 worker con 8 hilos, sin IA por destino y versión 2.2.0 |
| 2026-12-20 | [blog-completo-ia](quick/20261220-blog-completo-ia/) | «Crear blog con IA»: de un prompt, textos del blog y entradas revisables, siempre como borrador; «Ajustes del blog»; versión 2.3.0 |
| 2026-12-20 | [logo-favicon](quick/20261220-logo-favicon/) | Logo y favicon (plumilla con `#` calada), app instalable e imagen social por defecto; versión 2.4.0 |
| 2026-12-22 | [cuentas-usuarios](quick/20261222-cuentas-usuarios/) | Botón «Salir», alta de usuarios desde el panel (con invitación por email) y recuperación/registro visibles en el acceso; versión 2.5.0 |
| 2026-12-22 | [vista-previa-borradores](quick/20261222-vista-previa-borradores/) | Vista previa de borradores con el diseño publicado y botón «Guardar y ver vista previa»; versión 2.6.0 |
| 2026-12-24 | [imagen-destacada-y-fechas](quick/20261224-imagen-destacada-y-fechas/) | La imagen destacada viaja en los envíos a WordPress sin duplicarse; meses en español; versión 2.7.0 |
| 2026-12-24 | [no-repetir-destacada](quick/20261224-no-repetir-destacada/) | Casilla al enviar para no repetir en el texto la imagen destacada; versión 2.8.0 |
| 2026-12-26 | [privacidad-api-fechas-cabeceras](quick/20261226-privacidad-api-fechas-cabeceras/) | La API pública no enseña datos de la cuenta, las visitas no cambian la fecha de modificación y cabeceras de seguridad; versión 2.8.1 |
| 2026-12-27 | [buscador-etiquetas-rss](quick/20261227-buscador-etiquetas-rss/) | Buscador sin distinguir tildes, páginas por etiqueta y RSS con el texto completo; versión 2.9.0 |
| 2026-12-28 | [avisos-envio-casilla-destino](quick/20261228-avisos-envio-casilla-destino/) | Aviso de cambios sin reenviar a cada destino y casilla de la imagen repetida recordada por destino; versión 2.10.0 |
| 2026-12-28 | [publicablog](quick/20261228-publicablog/) | La aplicación pasa a llamarse PublicaBlog, con lema; los blogs ya instalados conservan su nombre; versión 2.11.0 |
| 2026-12-29 | [renombrar-repo-imagen](quick/20261229-renombrar-repo-imagen/) | Repositorio e imagen de Docker Hub pasan a `publicablog`; sin cambios en la aplicación |
| 2026-12-30 | [programar-publicacion](quick/20261230-programar-publicacion/) | Entradas programadas que se publican solas a su hora, sin tareas en segundo plano, y fechas en la hora del blog; versión 2.12.0 |
| 2026-12-31 | [entradas-relacionadas](quick/20261231-entradas-relacionadas/) | «Sigue leyendo» al final de cada entrada: hasta tres con etiquetas en común; versión 2.13.0 |
| 2027-01-01 | [landing-publicablog](quick/20270101-landing-publicablog/) | Página de presentación estática para `publicablog.com`, en `landing/`; sin cambios en la aplicación |
| 2027-01-01 | [correo-landing](quick/20270101-correo-landing/) | `hola@publicablog.com` en la sección de contacto de la página de presentación |
| 2027-01-01 | [licencia-precio](quick/20270101-licencia-precio/) | Archivo `LICENSE` (MIT), licencia de la fuente y pregunta «¿Cuánto cuesta?» en la página de presentación |
| 2027-01-01 | [registro-cerrado](quick/20270101-registro-cerrado/) | Registro público cerrado por defecto (`REGISTRATION_ENABLED`); versión 2.14.0, sin desplegar |

## Session Continuity

**Resume command:** definir siguiente milestone manualmente en `.planning/` (plugin GSD no disponible en este entorno)
**Previous milestone:** `.planning/milestones/v2.2-ROADMAP.md`

---
*v2.1 shipped — no tag (repo local, no commiteado todavía)*
