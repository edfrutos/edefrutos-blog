---
status: complete
date: 2026-12-30
---

# Resumen

- Programar, cambiar la fecha, quitar la programación y publicar ya, desde el editor y el panel.
- Las fechas visibles pasan de UTC a la hora del blog. `tzdata` en `requirements.txt`: Alpine no trae zonas horarias.
- Comprobado en Docker: la entrada se publicó sola en el segundo previsto; 2.11.0 → 2.12.0 → 2.11.0 → 2.12.0 arranca.
- Sin envío automático a los destinos.
