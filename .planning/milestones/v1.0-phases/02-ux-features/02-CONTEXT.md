# Phase 2: UX Features - Context

**Gathered:** 2026-05-20
**Status:** Ready for planning

<domain>
## Phase Boundary

Esta fase mejora la experiencia del blog con dos capacidades:
1. **Imágenes destacadas** — Mostrar una imagen representativa en el listado de posts (imagen izquierda 40%, texto derecha 60% en desktop; vertical en móvil)
2. **Formulario de contacto** — Página `/contacto` con 4 campos (nombre, email, asunto, mensaje), protección CSRF, anti-spam (honeypot + rate limiting), y envío de emails en background

</domain>

<decisions>
## Implementation Decisions

### Imágenes destacadas

- **D-01:** Agregar campo `featured_image_url` opcional al modelo Post para especificar la imagen destacada manualmente
- **D-02:** Layout responsivo — 40% imagen izquierda / 60% texto derecha en desktop; vertical (imagen arriba, texto abajo) en móvil
- **D-03:** Lazy loading nativo con atributo HTML `loading="lazy"` (cero dependencias JavaScript)
- **D-04:** Placeholder visual genérico cuando no hay imagen destacada (icono o imagen por defecto)

### Formulario de contacto

- **D-05:** Ruta dedicada `/contacto` como página completa
- **D-06:** 4 campos en el formulario: Nombre, Email, Asunto, Mensaje
- **D-07:** Confirmación con mensaje flash después del envío exitoso (mantiene usuario en `/contacto`)
- **D-08:** Enlace "Contacto" visible en navbar (entre "Inicio" y perfil/login)

### Protección y seguridad

- **D-09:** Protección CSRF con Flask-WTF (librería completa con formularios y validación)
- **D-10:** Anti-spam con honeypot + rate limiting (máximo 3 envíos por IP/hora, sin CAPTCHA)
- **D-11:** Validación híbrida — HTML5 `required`/`email` en cliente + validación completa backend con Flask-WTF

### Email system

- **D-12:** Envío de emails en thread secundario para no bloquear requests (Python `threading`, cero dependencias externas como Celery)
- **D-13:** Emails de contacto llegan al admin configurado en `ADMIN_EMAIL` (.env)

### Claude's Discretion

- Dimensiones exactas del placeholder visual (puede ser un SVG simple, icono, o imagen estática)
- Texto del mensaje de confirmación flash (success)
- Límite exacto de caracteres para el campo mensaje (textarea)
- Estrategia de limpieza de rate limit (tiempo de expiración, almacenamiento en memoria vs Redis)

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Requirements
- `.planning/REQUIREMENTS.md` — Requirements IMG-01 to IMG-05 (featured images), CONT-01 to CONT-06 (contact form)

### Codebase patterns
- `models/post.py` — Post model structure and field patterns
- `templates/blog.html` — Current card layout for posts
- `templates/base.html` — CSS variables, navbar structure, existing form styling
- `views/main.py` — Blueprint pattern for routes

No external specs — requirements fully captured in decisions above.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- **Card component** (`templates/blog.html` líneas 16-50) — Sistema de cards ya establecido con `.card` class, flex layout, y estructura consistente
- **CSS variables** (`templates/base.html` líneas 8-20) — Paleta de colores ya definida (--primary, --success, --error, etc.)
- **Flash messages** (`templates/base.html` líneas 88-110) — Sistema de mensajes flash ya implementado con categorías (success, error, warning, info)
- **Navbar** (`templates/base.html` líneas 379-421) — Estructura de navegación con `.nav-links` donde agregar enlace de contacto

### Established Patterns
- **Blueprint pattern** — Todos los views organizados en blueprints (`views/main.py`, `views/auth.py`, `views/admin.py`)
- **Jinja2 templates con base.html** — Herencia de templates con `{% extends "base.html" %}` y blocks
- **Responsive flex layout** — Ya existe patrón de `.flex`, `.items-center`, `.justify-between` en CSS
- **Form styling** — Inputs, textareas y labels ya tienen estilos consistentes (líneas 158-190 de base.html)

### Integration Points
- **Modelo Post** — Agregar campo `featured_image_url` en `models/post.py`
- **Vista blog** — Modificar `templates/blog.html` para renderizar imagen destacada si existe
- **Nueva blueprint o ruta** — Crear ruta `/contacto` en `views/main.py` o nuevo `views/contact.py`
- **Navbar** — Agregar enlace `<li><a href="{{ url_for('main.contact') }}">Contacto</a></li>` en base.html

</code_context>

<specifics>
## Specific Ideas

- Usuario quiere campo **featured_image_url especificable** en lugar de extraer automáticamente la primera imagen — permite control manual por post
- Layout **40/60 responsivo** en lugar de ratio fijo — mejor experiencia en móvil
- **Lazy loading nativo** preferido sobre bibliotecas JavaScript — filosofía de mantener dependencias mínimas
- **Flask-WTF** para CSRF en lugar de implementación manual — aprovechar librería robusta
- **Threading** para emails en lugar de Celery — evitar complejidad de infraestructura adicional (Redis/RabbitMQ) para volumen bajo

</specifics>

<deferred>
## Deferred Ideas

Ninguna — la discusión se mantuvo dentro del scope de la fase.

</deferred>

---

*Phase: 02-ux-features*
*Context gathered: 2026-05-20*
