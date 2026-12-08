# Phase 47: Envío revisado — Research

**Fecha:** 2026-12-08
**Requisitos:** SEND-01, SEND-02, SEND-03, SEND-04

## 1. WordPress REST API

- Crear: `POST /wp-json/wp/v2/posts` (JSON `title`, `content`, `excerpt`, `status`, `tags` como IDs) → 201 con `id`, `link`, `status`.
- Actualizar: `POST /wp-json/wp/v2/posts/<id>` → 200. Entrada inexistente: 404 (`rest_post_invalid_id`).
- Etiquetas: `GET /wp-json/wp/v2/tags?search=<nombre>&per_page=100` (nombre con entidades HTML; se compara con `html.unescape` + `casefold`); crear con `POST /wp-json/wp/v2/tags`; si ya existe, 400 `term_exists` con `data.term_id`. Crear etiquetas exige permisos de gestión de términos: si se rechaza, la etiqueta se omite con aviso.

## 2. Decisiones

| Tema | Decisión | Motivo |
|---|---|---|
| Imágenes (SEND-02) | **URL absoluta al blog**: `src`/`srcset`/`href` que empiezan por "/" se convierten con `absolute_url()` (`SITE_URL`) | Sin subidas ni duplicados en la biblioteca; el blog sigue siendo la fuente. Requiere que el blog sea público. Subir a la biblioteca de medios queda como mejora futura |
| HTML | `render_post_markdown()` (extraído del filtro Jinja `markdown`) | Mismo pipeline que el blog |
| Extracto | `summary` o, si no hay, texto plano del Markdown, con `truncate_meta_description` (≤ 160) | Coherente con la meta description |
| Reenvío (SEND-03) | Se actualiza el `remote_id` del último envío **correcto** a ese destino; si devuelve 404/410, se crea otra y se avisa | No duplica; un error intermedio no hace olvidar el ID |
| Estado al actualizar | No se envía `status` | No despublicar ni publicar algo que el autor cambió a mano en WordPress |
| "Revisada" (SEND-01) | Página de envío con resumen de lo que se envía y casilla obligatoria "He revisado la entrada" | El envío es siempre una acción explícita de un administrador |
| Registro | `PostSend` por intento: fecha, destino, estado, código, acción, mensaje (con avisos), ID/URL/estado remotos y quién lo envió; borrado en cascada con la entrada o el destino | SEND-03 |
| Errores (SEND-04) | 401/403/3xx/5xx como en la prueba de conexión; 400 con el mensaje de WordPress en texto plano (≤ 200); 404 de ruta; timeouts/red → `unreachable`. Todo síncrono con timeout de 10 s por petición | Mensaje accionable sin bloquear el CMS |
| Enlace remoto | Solo `http(s)://` | Evita `javascript:` en el historial |

## 3. Limitaciones conocidas

- Las clases de maquetación de imágenes (`{.left}`, `{.right}`…) llegan al HTML pero dependen del tema de WordPress.
- No hay bloqueo contra un doble clic que envíe dos veces a la vez la primera vez (crearía dos entradas remotas).
- Envío síncrono: con muchas etiquetas nuevas son varias peticiones seguidas (cada una con su timeout).
