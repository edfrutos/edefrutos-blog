---
type: quick
slug: breadcrumb-namedtuple
created: 2026-12-06
origin: pendientes fuera de alcance de /code-review 7c02351
---

# Quick: tipo `Breadcrumb` para las migas de pan

## Problema

`breadcrumb_list_json_ld(items: list[tuple[str, str]])`: el orden (nombre, url) solo
lo documenta el docstring; nada impide pasar (url, nombre).

## Cambios

1. `utils/seo_helpers.py`: `class Breadcrumb(NamedTuple)` con `name` y `url`;
   `breadcrumb_list_json_ld(items: Sequence[Breadcrumb])`; los dos llamadores lo usan.
2. Test directo de `breadcrumb_list_json_ld` (posiciones y orden).

## Verificación

Pyright estricto y suite unitaria sin regresiones.
