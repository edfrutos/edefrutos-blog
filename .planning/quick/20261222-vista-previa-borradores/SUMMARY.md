---
status: complete
date: 2026-12-22
---

# Resumen

- Ruta de vista previa con `X-Robots-Tag: noindex`, `Cache-Control: no-store`, sin canonical, Open Graph
  ni JSON-LD, y sin sumar visitas. Los borradores siguen dando 404 en `/post/<slug>`, también al admin.
- `action=preview` guarda sin cambiar el estado (una nueva queda en borrador) y redirige a la vista previa.
- En publicadas no se ofrece «Guardar y ver», porque guardar ya cambia lo que ven los lectores.
- Versión 2.6.0, `ASSET_VERSION` 9, sin migraciones. 494 unitarias, 138 de integración, 14 E2E, Pyright 0.
