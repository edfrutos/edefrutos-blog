# Phase 18: Upload dual-format - Context

**Gathered:** 2026-05-21
**Status:** Ready for planning

<domain>
## Phase Boundary

Cada imagen subida vía **EasyMDE** (`POST /admin/upload-image`) persiste un par `{uuid}.jpg` + `{uuid}.webp` en `static/uploads/`, usando `optimize_image_variants_for_upload` de la fase 17. La respuesta JSON a EasyMDE sigue exponiendo solo la URL JPEG. Esta fase añade `webp_url_for_jpeg` para que la fase 19 pueda emitir `<picture>` cuando exista companion.

Fuera de alcance: avatars (`views/auth.py`), macro `<picture>` en templates, re-proceso batch de uploads históricos, AVIF/CDN/flask-imagekit.

</domain>

<decisions>
## Implementation Decisions

### Helper URL companion (`webp_url_for_jpeg`)
- **D-01:** Entrada: ruta relativa bajo static (ej. `uploads/abc123.jpg`), no URL absoluta ni path de disco.
- **D-02:** Salida cuando companion existe: URL pública vía `url_for('static', filename='uploads/{uuid}.webp')`.
- **D-03:** Salida cuando companion no existe: `None` (uploads antiguos, fallo parcial WebP, o path fuera de alcance).
- **D-04:** Ubicación: `utils/image_helpers.py` (misma capa que el pipeline de optimización).
- **D-05:** Alcance del helper: solo paths bajo `uploads/` con extensión `.jpg`; otros paths → `None`.

### Política de fallos y presupuesto
- **D-06:** Si falla la escritura `.webp` tras guardar `.jpg` correctamente: mantener JPEG, responder **200** con URL JPEG (degradación graceful).
- **D-07:** Si WebP (o JPEG) supera `UPLOAD_OPTIMIZED_MAX_BYTES` tras optimizar: guardar igual y `logger.warning` por formato (`image_optimize_over_budget`) — paridad con comportamiento JPEG actual.
- **D-08:** Si `optimize_image_variants_for_upload` lanza: **400** JSON `'No se pudo procesar la imagen'` (sin cambio respecto a hoy).
- **D-09:** Cuando solo queda JPEG (fallo WebP u omisión): `logger.warning` con motivo explícito (`webp_write_failed` / equivalente).

### Orden de escritura y API
- **D-10:** Una llamada a `optimize_image_variants_for_upload` → escribir bytes JPEG y WebP del dataclass.
- **D-11:** Orden en disco: primero `.jpg`, luego `.webp` (EasyMDE solo depende del JPEG).
- **D-12:** Nombres: `{uuid.uuid4().hex}.jpg` + `{uuid.uuid4().hex}.webp` (mismo hex).
- **D-13:** Un solo `os.makedirs(upload_folder)` antes del par.

### Límite de alcance y tests
- **D-14:** Solo ruta `upload_image` en `views/admin.py`; no avatar ni otros uploads en esta fase.
- **D-15:** Tests: unit del helper + integración upload con mock/tmp filesystem (roadmap); no script batch histórico.

### Claude's Discretion
- Nombre exacto de claves en logs de warning (`image_optimize_over_budget` vs campos separados `jpeg`/`webp`).
- Factorización interna (función privada `_write_upload_pair` vs inline en `upload_image`).
- Detalle de tests integración (tmpdir vs mock `open`/`os.path.exists`).

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Roadmap y requisitos
- `.planning/ROADMAP.md` — Goal fase 18, success criteria, dependencia fase 17
- `.planning/REQUIREMENTS.md` — PERF-01 (upload), PERF-01d (helper companion)
- `.planning/PROJECT.md` — Constraints Pillow-only, JPEG fallback, sin batch histórico

### Fase 17 (API dual ya implementada)
- `.planning/phases/17-pipeline-webp/17-RESEARCH.md` — API `OptimizedImageVariants`, escalera independiente, fase 18 = persistencia
- `.planning/phases/17-pipeline-webp/17-PATTERNS.md` — Patrones upload admin, tests `_assert_webp`
- `.planning/phases/17-pipeline-webp/17-01-SUMMARY.md` — Entregables verificados fase 17

### Código de referencia
- `utils/image_helpers.py` — `optimize_image_variants_for_upload`, lugar del nuevo helper
- `views/admin.py` — `upload_image()` (~L329–388): verify Pillow, optimize, guardar, JSON EasyMDE
- `tests/unit/utils/test_image_helpers.py` — Patrón tests existentes para extender

### Research milestone
- `.planning/research/FEATURES.md` — Contexto WebP/LCP si aplica (referencia milestone v1.5)

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `optimize_image_variants_for_upload` → `OptimizedImageVariants(jpeg, webp)` listo para consumir en upload.
- `optimize_image_bytes_for_upload` — wrapper legacy; upload debe migrar a variants, no duplicar llamadas.
- Flujo actual `upload_image`: validación extensión/tamaño, `img.verify()`, UUID `.jpg`, `url_for('static', filename=f'uploads/{filename}')`.

### Established Patterns
- Respuesta EasyMDE: `jsonify({'data': {'filePath': url}})` con URL JPEG únicamente.
- Over-budget: warning log + persistir fichero (no fallar upload).
- Upload folder desde `current_app.config['UPLOAD_FOLDER']` vía `_cfg_str` en admin.

### Integration Points
- `views/admin.py` `upload_image` — único punto de escritura dual en fase 18.
- `utils/image_helpers.py` — nuevo `webp_url_for_jpeg` consumido en fase 19 (templates); implementar y testear aquí.
- Static: `static/uploads/{uuid}.jpg` + `static/uploads/{uuid}.webp`.

</code_context>

<specifics>
## Specific Ideas

- Degradación explícita: "mejor JPEG servido que upload roto" si WebP falla en disco.
- Helper acotado a `uploads/` evita suposiciones sobre avatars u otras carpetas sin companion.

</specifics>

<deferred>
## Deferred Ideas

- Avatar dual-format (`views/auth.py`) — fase propia o backlog si se desea paridad.
- Script re-proceso uploads históricos sin `.webp` — milestone deferred (PROJECT.md).
- Macro Jinja `<picture>` y post-proceso Markdown — fase 19.
- Generación WebP on-the-fly al servir — fuera de stack static actual.

</deferred>

---

*Phase: 18-upload-dual-format*
*Context gathered: 2026-05-21*
