# Phase 27: Dynamic sitemap - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-26
**Phase:** 27-Dynamic sitemap
**Areas discussed:** Páginas estáticas, Paginación, lastmod, Campos XML

---

## Páginas estáticas incluidas

| Option | Description | Selected |
|--------|-------------|----------|
| Blog + contacto | /blog, /contacto y posts; sin auth/admin | ✓ |
| Blog + contacto + /info | Incluir página técnica | |
| Solo posts | Sin /blog ni /contacto | |
| Tú decides | Alineado con roadmap | |

**User's choice:** Blog + contacto
**Notes:** Confirmado excluir auth, admin y API.

## URL del listado / home

| Option | Description | Selected |
|--------|-------------|----------|
| Solo /blog | / redirige; una URL de listado | ✓ |
| Incluir / y /blog | Ambas URLs | |
| Solo / | Raíz como home | |

**User's choice:** Solo /blog

---

## Paginación del listado

| Option | Description | Selected |
|--------|-------------|----------|
| Solo /blog (página 1) | Sin ?page=N | ✓ |
| Todas las páginas | /blog?page=2… | |
| Sin URL de listado | Solo /post/<slug> | |

**User's choice:** Solo /blog (página 1)

---

## lastmod en posts

| Option | Description | Selected |
|--------|-------------|----------|
| updated_at | Refleja ediciones recientes | ✓ |
| published_at | Fecha original | |
| max(updated_at, published_at) | El más reciente | |

**User's choice:** updated_at

## lastmod en /blog y /contacto

| Option | Description | Selected |
|--------|-------------|----------|
| Último post publicado | max(updated_at) de posts publicados | ✓ |
| Omitir lastmod | Solo loc | |
| Fecha fija de deploy | Constante | |

**User's choice:** Último post publicado (max updated_at)

---

## Campos XML opcionales

| Option | Description | Selected |
|--------|-------------|----------|
| Mínimo: loc + lastmod | Sin changefreq/priority | ✓ |
| Completo | Con changefreq y priority | |
| Tú decides | Estándar sitemap.org válido | |

**User's choice:** Mínimo: loc + lastmod

---

## Claude's Discretion

- Generación XML (template vs ElementTree vs string builder)
- Cache headers
- Orden de URLs en el documento
- Omitir lastmod en estáticas cuando no hay posts publicados

## Deferred Ideas

- robots.txt, canonical, meta home/listado — fases 28–29
- /info — no incluido en sitemap v1.8 fase 27
