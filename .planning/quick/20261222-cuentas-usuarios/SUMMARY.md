---
status: complete
date: 2026-12-22
---

# Resumen

- Cabecera: botón «Salir» junto al avatar; el menú del avatar conserva «Cerrar sesión».
- `/admin/users/new`: cuenta aprobada y activa. Sin contraseña exige correo configurado y envía
  `email/invite.html` con un enlace de 72 h (`generate_reset_token(hours=...)`); si el envío falla, la
  cuenta se crea y se avisa al admin.
- Acceso: recuperación y registro como botones. Versión 2.5.0, `ASSET_VERSION` 8, sin migraciones.
- 486 unitarias, 137 de integración, 14 E2E y Pyright sin errores; capturas en escritorio y móvil.
