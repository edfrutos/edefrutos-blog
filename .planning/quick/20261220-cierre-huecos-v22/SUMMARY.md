---
slug: cierre-huecos-v22
status: complete
date: 2026-12-20
---

# Resumen

- **G1:** retirados «IA para este destino» y «Modelo» (formulario, validación, vista). Las columnas
  siguen en la BD, sin uso. DEST-01 ajustado.
- **D1:** `ProxyFix` según `TRUSTED_PROXY_HOPS` (1 en producción, 0 en el resto); no se confía en
  `X-Forwarded-Host`. Los enlaces de los correos usan `absolute_url()` (`SITE_URL`).
- **D2:** Gunicorn con 1 worker y 8 hilos en `Dockerfile` y `DEPLOY.md`.
- `APP_VERSION = '2.2.0'`.
- Tests nuevos: `tests/unit/test_proxy.py`.

## Antes del cambio, en producción
`GET https://blog.efjdev.com/admin` redirigía a `http://blog.efjdev.com/admin/`: el `Host` llega
bien y el esquema no. Las plantillas de Plesk para proxy envían `X-Forwarded-For` pero no
`X-Forwarded-Proto`; la regla concreta del contenedor no se pudo leer (permisos).

## Pendiente tras desplegar
Comprobar en producción que el límite de `/contacto` es por visitante (que la regla de Plesk
envía `X-Forwarded-For`).

## Comprobado
- `pytest`: 569 passed. E2E: 12 passed. Pyright: 0 errores.
- Imagen construida y arrancada en modo producción con cabeceras de proxy simuladas: `/admin`
  redirige a https, `/contacto` da 429 al cuarto envío del mismo visitante y no a otro, acceso y
  formularios correctos con y sin `X-Forwarded-Proto`; un solo worker.
