# Phase 2: UX Features - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-20
**Phase:** 02-ux-features
**Areas discussed:** Imágenes destacadas, Fallback visual, Formulario de contacto, Anti-spam, CSRF Protection, Email queuing, Navegación, Validación

---

## Imágenes destacadas

### Extracción

| Option | Description | Selected |
|--------|-------------|----------|
| Primera imagen siempre | Simple y automático (recomendado) | |
| Permitir especificar cuál | Campo adicional en el modelo | ✓ |
| Detección inteligente | Primera no-icono, con tamaño mínimo | |

**User's choice:** Permitir especificar cuál
**Notes:** Usuario prefiere control manual con campo `featured_image_url` en el modelo Post

### Layout

| Option | Description | Selected |
|--------|-------------|----------|
| Fijo 40/60 | Imagen izquierda 40%, texto derecha 60% | |
| Responsivo | 40/60 en desktop, vertical en móvil | ✓ |
| Ajustable | Ratio configurable por post | |

**User's choice:** Responsivo
**Notes:** Mejor experiencia móvil con layout vertical (imagen arriba, texto abajo)

### Optimización

| Option | Description | Selected |
|--------|-------------|----------|
| Lazy loading nativo | HTML loading="lazy" (recomendado, cero dependencias) | ✓ |
| Biblioteca | LazyLoad.js con placeholders | |
| Manual | Intersection Observer custom | |

**User's choice:** Lazy loading nativo
**Notes:** Filosofía de mantener dependencias JavaScript mínimas

---

## Fallback visual

| Option | Description | Selected |
|--------|-------------|----------|
| Placeholder visual | Imagen genérica o icono | ✓ |
| Gradiente temático | Color basado en tags o categoría | |
| Sin espacio de imagen | Sólo texto, layout adaptado | |
| Iniciales del título | Como avatares de usuario | |

**User's choice:** Placeholder visual
**Notes:** Imagen genérica o icono cuando post no tiene featured_image_url

---

## Formulario de contacto

### Ubicación

| Option | Description | Selected |
|--------|-------------|----------|
| Ruta dedicada /contacto | Página completa (recomendado para blog) | ✓ |
| Sección en footer | Visible en todas las páginas | |
| Modal flotante | Botón en navbar abre modal | |

**User's choice:** Ruta dedicada /contacto
**Notes:** Página completa más apropiada para formulario de contacto

### Campos

| Option | Description | Selected |
|--------|-------------|----------|
| 3 campos | Nombre, Email, Mensaje (mínimo viable) | |
| 4 campos | Nombre, Email, Asunto, Mensaje (recomendado) | ✓ |
| 5+ campos | Incluir teléfono, empresa, etc. | |

**User's choice:** 4 campos
**Notes:** Incluir campo Asunto para mejor organización de mensajes

### Confirmación

| Option | Description | Selected |
|--------|-------------|----------|
| Mensaje flash | Simple, mantiene usuario en /contacto (recomendado) | ✓ |
| Página de agradecimiento | Redirige a /contacto/gracias | |
| Modal de confirmación | Overlay con mensaje de éxito | |

**User's choice:** Mensaje flash
**Notes:** Mantiene usuario en la misma página, experiencia más fluida

---

## Anti-spam

| Option | Description | Selected |
|--------|-------------|----------|
| Honeypot solo | Campo oculto, bloqueado si se llena | |
| Honeypot + Rate limiting | Máx 3 envíos por IP/hora (recomendado) | ✓ |
| Protección completa | Honeypot + Rate limiting + tiempo mínimo de llenado | |

**User's choice:** Honeypot + Rate limiting
**Notes:** Balance entre protección efectiva y no agregar fricción al usuario

---

## CSRF Protection

| Option | Description | Selected |
|--------|-------------|----------|
| Flask-WTF | Librería completa con formularios y validación (recomendado) | ✓ |
| Tokens manuales | Generar y validar CSRF tokens custom | |
| Session-based | Token en sesión Flask sin librería | |

**User's choice:** Flask-WTF
**Notes:** Aprovechar librería robusta en lugar de implementación manual

---

## Email queuing

| Option | Description | Selected |
|--------|-------------|----------|
| Síncrono simple | Envío directo en el request (rápido de implementar) | |
| Threading | Thread secundario para no bloquear (recomendado, cero dependencias) | ✓ |
| Celery + Redis | Queue completa con reintentos (más robusto, más setup) | |

**User's choice:** Threading
**Notes:** Evita complejidad de Celery/Redis para volumen bajo de emails

---

## Navegación

| Option | Description | Selected |
|--------|-------------|----------|
| Enlace en navbar | Visible en todas las páginas (recomendado) | ✓ |
| Enlace en footer | Más discreto | |
| Navbar + Footer | Máxima visibilidad | |

**User's choice:** Enlace en navbar
**Notes:** Mayor visibilidad, consistente con otros enlaces de navegación

---

## Validación

| Option | Description | Selected |
|--------|-------------|----------|
| Solo servidor | Validación completa en backend, HTML5 validation nativa | |
| Cliente básico + Servidor | HTML5 required/email + validación backend completa (recomendado) | ✓ |
| Cliente avanzado + Servidor | JavaScript custom + validación backend | |

**User's choice:** Cliente básico + Servidor
**Notes:** HTML5 validation nativa para feedback inmediato, validación backend completa con Flask-WTF

---

## Claude's Discretion

- Dimensiones exactas del placeholder visual
- Texto específico de mensaje de confirmación flash
- Límite de caracteres para textarea
- Estrategia de almacenamiento y limpieza de rate limit

## Deferred Ideas

Ninguna — discusión se mantuvo dentro del scope de la fase
