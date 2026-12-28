---
status: complete
date: 2026-12-28
---

# Resumen

- La aplicación se llama PublicaBlog, con su lema, en `/info`, el pie del administrador, los identificadores HTTP, la
  exportación WXR y la documentación (`PublicaBlog.md`, antes `Flask Blog CMS.md`).
- Un blog nuevo nace con ese nombre y el lema como descripción. Los que ya tenían usuarios conservan los textos que
  mostraban: los guarda la migración `l52publicablog01`. Vuelta atrás en `DEPLOY.md`. Versión 2.11.0.
- Sin cambiar: repositorio, imagen de Docker Hub, contenedor y volumen de `run_flask.sh`.

## Comprobado
- 714 unitarias e integración, 16 E2E y Pyright sin errores.
- Con imágenes Docker: 2.10.0 → 2.11.0 → 2.10.0 → 2.11.0 mantiene «EdeFrutos Blog»; instalación nueva, «PublicaBlog».
