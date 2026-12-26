---
status: complete
date: 2026-12-26
---

# Resumen

- API pública: del autor solo `full_name`; `/api/status` sin número de usuarios.
- `/health` público con estado, BD, versión y hora; email, IA y destinos solo para administradores. `/health/email`,
  `/metrics` e `/info` piden sesión de administrador. Un fallo de BD ya no enseña el texto del error.
- Las visitas no cambian `updated_at`, y el contador suma en la propia base de datos. Las fechas ya alteradas no se
  corrigen: se quedan en la última visita anterior al despliegue hasta que se edite la entrada.
- `utils/security_headers.py`: CSP (sin restringir scripts ni estilos), X-Frame-Options, nosniff, Referrer-Policy,
  Permissions-Policy y HSTS de 180 días por HTTPS. CORS solo en `/api/*`.
- Versión 2.8.1, sin migraciones ni variables nuevas.

## Comprobado
- Unitarias, integración, 14 E2E, Pyright e imagen Docker arrancada con `X-Forwarded-Proto: https`.
