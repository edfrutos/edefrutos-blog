---
type: quick
slug: avisos-leves-revision
status: complete
completed: 2026-12-05
origin: /code-review 7c02351...HEAD (avisos leves de ambos ejes)
---

# Resumen: avisos leves de la revisión

| # | Aviso | Commit | Resultado |
|---|---|---|---|
| 1 | canonical + hreflang copiados en 3 plantillas | `a63f343` | Macro `canonical_links(url)` en `templates/macros/seo.html`; HTML idéntico |
| 2 | Flash «Se le ha notificado por email» aunque falle | `f0b9bb0` | `_queue_user_notification()`: warning si el correo no está configurado o falla al encolar; 5 tests |
| 3 | `static/images/edefrutos-blog.jpg` (684 KB) sin usar | `29fd1ff` | Borrada (decisión del usuario) |
| 4 | `app_complex.py` crea el admin con `admin123` | «chore: eliminar app_simple.py y app_complex.py» | Borrados `app_complex.py` y `app_simple.py`, inactivos (decisión del usuario); limpieza de `BLACKBOX.md` y `.gitallowed` |

## Verificación

- `pytest tests`: 206 passed, 11 deselected.
- `pyright views/admin.py` (estricto): 0 errores.

## No abordado (juicios de la revisión, sin acción)

- `list[tuple[str, str]]` en `breadcrumb_list_json_ld` → posible `NamedTuple`.
- Wrappers `_template_*` en `app.py` que solo delegan: es el patrón del proyecto.
- `.planning/codebase/TESTING.md` desfasado (dice que no se usa pytest).
- `playwright install --with-deps` sigue ejecutando `apt-get` en cada run de e2e.
