---
slug: cierre-huecos-v22
date: 2026-12-20
---

# Cerrar los huecos de la auditoría v2.2 (G1, D1, D2)

## Tareas
1. **G1:** quitar «IA para este destino» y «Modelo» del formulario, la validación y la vista. Las
   columnas `ai_provider`/`ai_model` se quedan en la BD sin usar: sin migración destructiva, se
   puede volver a la imagen anterior. Ajustar DEST-01.
2. **D1:** `ProxyFix` con `TRUSTED_PROXY_HOPS` (1 en producción, 0 en el resto) para la IP real del
   visitante. Los enlaces de los correos salen de `SITE_URL` (`absolute_url`), no de la petición:
   Plesk no garantiza `X-Forwarded-Proto`, y así tampoco dependen de la cabecera `Host`.
3. **D2:** un worker de Gunicorn con 8 hilos (misma concurrencia, límites en memoria exactos).
4. `APP_VERSION = '2.2.0'`.
5. Tests, documentación (`DEPLOY.md`, `.env.example`, guía) y auditoría al día.
