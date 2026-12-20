---
status: complete
date: 2026-12-20
---

# Resumen

- `/admin/blog/ai`: un prompt da nombre, descripción, presentación y de 3 a 10 entradas, editables.
  Las marcadas se generan de una en una y se guardan como borrador; las fallidas se reintentan.
- `/admin/blog/settings` y tabla `site_settings`: sustituyen al nombre fijo «EdeFrutos Blog» en
  cabecera, `<title>`, Open Graph y JSON-LD. Vacío = valores de antes. La portada muestra la
  presentación. El `<title>` de `/blog` pasa de «Blog» al nombre del blog.
- La propuesta va por SSE con latidos cada 10 s. La petición usa el límite de IA común.
- `APP_VERSION = '2.3.0'`.

## Comprobado
- 471 tests unitarios, 134 de integración, 14 E2E y Pyright sin errores; revisión visual.
- Docker: 2.2.0 → 2.3.0 migra y arranca. Volver a 2.2.0 exige `db downgrade` antes (DEPLOY.md).

## Pendiente
- Probar con la API real: calidad de la propuesta y de los textos, y duración.
- La propuesta no se guarda: al recargar la página se pierde (los borradores creados, no).
