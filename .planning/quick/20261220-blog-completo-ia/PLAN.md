---
slug: blog-completo-ia
date: 2026-12-20
---

# Crear un blog completo con IA a partir de un prompt

## Decisiones del usuario
- Alcance: nombre, descripción, presentación **y** varias entradas, a partir de un solo prompt.
- Todo lo generado queda como borrador; la IA nunca publica.

## Tareas
1. `SiteSettings` (tabla de una fila, migración `j49sitesettings01`) con nombre, descripción y
   presentación. Vacío = valores actuales. Sustituye al nombre fijo en plantillas y metadatos.
2. `/admin/blog/settings`: edición manual de esos textos.
3. `utils/ai/blog_plan.py`: propuesta estructurada (3–10 entradas) y petición de cada entrada.
4. `/admin/blog/ai`: prompt → propuesta editable → se generan, de una en una, las entradas marcadas.
   Los textos del blog solo cambian cuando el administrador los guarda.
5. La propuesta no llega en streaming: se envían latidos SSE para que el proxy no corte a los 60 s.
6. Tests unitarios, de integración y E2E con `FakeProvider`.

## Fuera de alcance
Guardar propuestas en la BD, publicar sin revisión, imágenes, varios blogs en la misma instalación.
