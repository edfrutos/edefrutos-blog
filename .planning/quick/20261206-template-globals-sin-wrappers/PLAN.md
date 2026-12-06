---
type: quick
slug: template-globals-sin-wrappers
created: 2026-12-06
origin: pendientes fuera de alcance de /code-review 7c02351
---

# Quick: registrar los template globals sin wrappers

## Problema

`create_app()` define 14 funciones `_template_*` que solo llaman a la función de
`utils/` con el mismo nombre (Middle Man). Cada helper nuevo añade otras 3 líneas.

## Cambios

`app.add_template_global(helper)` en un bucle sobre una tupla de las funciones;
Flask usa `__name__`, que coincide con el nombre que usaban las plantillas. Se
elimina `from models.post import Post`, que solo servía para anotar los wrappers
(los modelos se registran en `models/__init__.py`).

## Verificación

Suite completa (las plantillas usan todos los globals) y Pyright estricto en `app.py`.
