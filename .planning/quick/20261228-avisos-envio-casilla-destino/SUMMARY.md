---
status: complete
date: 2026-12-28
---

# Resumen

- `utils/destinations/sync.py`: huella de lo enviado y estado por destino activo. Un envío fallido no quita el aviso;
  despublicar, visitar o guardar sin cambios no lo provoca. Reemplazar un fichero de imagen conservando su URL no se detecta.
- Avisos: «Sin reenviar» en el panel, franja en el editor y «Al día» / «Hay cambios sin enviar» en la página de envío.
- La casilla de la imagen repetida se guarda en el destino al enviar, solo si se ha ofrecido; `admin-send.js` la ajusta
  al cambiar de destino.
- Migración `k51sendsync01` (dos columnas). Vuelta atrás documentada en `DEPLOY.md`. Versión 2.10.0, `ASSET_VERSION` 11.

## Comprobado
- 710 unitarias e integración, 16 E2E y Pyright sin errores.
