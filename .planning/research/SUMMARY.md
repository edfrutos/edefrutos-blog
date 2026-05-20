# Project Research Summary

**Project:** edefrutos-blog (Flask Blog CMS)
**Domain:** Personal blog with CMS, featured images, contact forms, and type safety
**Researched:** 2026-05-20
**Confidence:** HIGH

## Executive Summary

Este es un blog personal Flask con necesidades específicas: **type hints completos** para mantenibilidad, **featured images** automáticas desde contenido Markdown, y **formulario de contacto** con email vía Gmail. La investigación revela un camino claro: Flask 3.1.3 con type annotations nativas (sin stubs), Pillow 12.2.0 para procesamiento de imágenes con lazy loading 2-15x más rápido, y Flask-WTF para CSRF protection obligatoria.

La estrategia recomendada es **incremental por capas**: establecer type hints en models → utils → views **antes** de agregar features nuevas. Esto previene la "type pollution" con `Any` que anularía el trabajo de typing. Featured images se extraen vía TreeProcessor (no regex frágiles), procesando AST de Markdown correctamente. El formulario de contacto **no puede deployarse sin CSRF protection y email queuing** — ambos son blockers críticos de seguridad/UX.

Los riesgos principales son **técnicos, no de dominio**: type hints mal implementados propagan `Any` anulando type checking, CSRF ausente permite ataques, email síncrono bloquea requests 2-5s, y Gmail App Passwords pueden revocarse silenciosamente causando fallas invisibles.

## Key Findings

### Recommended Stack

Flask 3.1.3 es el core framework (última release Feb 2026 con fix de seguridad) que incluye type annotations nativas. SQLAlchemy 2.0+ con `Mapped[type]` annotations permite type checking sin plugins mypy. Pillow 12.2.0 (April 2026) introduce lazy plugin loading que acelera `Image.open()` hasta 15.6x.

**Core technologies:**
- **Flask 3.1.3**: Web framework con type annotations nativas
- **Pillow 12.2.0**: Image processing con lazy loading 2-15x más rápido
- **Flask-WTF 1.3.0**: Form validation + CSRF protection automática
- **Pyright 1.1.409**: Type checker (97.8% conformance vs mypy 58.3%)

### Expected Features

**Must have (table stakes):**
- Featured image en blog listing
- Optimización de imágenes (<200KB, WebP)
- Formulario de contacto minimalista (3-4 campos)
- Protección anti-spam sin CAPTCHA (honeypot + rate limiting)

**Should have (competitive):**
- Lazy loading de imágenes (LCP optimization)
- Accesibilidad WCAG 2.2
- Respuesta automática con tiempo estimado

**Defer (v2+):**
- Auto-generación de OG images (high complexity)

### Architecture Approach

La arquitectura sigue el patrón estándar Flask Blueprint con separación en capas: models → utils → views → templates. La extensión clave es **type hints completos usando SQLAlchemy 2.0 `Mapped[]` annotations**. Extracción de featured images usa **TreeProcessor de Python-Markdown** que parsea AST en lugar de regex.

**Major components:**
1. **Type-Annotated Models** — SQLAlchemy 2.0 `Mapped[type]` + `mapped_column()`
2. **Markdown Helpers** — TreeProcessor extrae primera imagen del AST
3. **Contact Blueprint** — Validación + email queuing + CSRF protection

### Critical Pitfalls

1. **Type Hint Pollution vía `Any`** — Prevención: Nunca usar `Any` como quick fix; `--warn-return-any` desde día 1
2. **CSRF Protection Missing** — **BLOCKER para Fase 2**; Flask-WTF obligatorio antes de implementar forms
3. **Email Sending Blocks Requests** — Queue con RQ/Celery/threading; NUNCA `mail.send()` directo
4. **Gmail App Passwords Silently Fail** — Logging + health check endpoint obligatorios
5. **Optional[T] Without None Checks** — Early return pattern establecido en Fase 1

## Implications for Roadmap

### Phase 1: Type Hints Foundation
**Rationale:** Establece base tipada; previene deuda técnica. Models son fundación.

**Delivers:** Models con `Mapped[type]`, utilities tipadas, views con `ResponseReturnValue`, mypy/Pyright en CI

**Avoids:** Type pollution, SQLAlchemy relationship errors, None crashes

---

### Phase 2: Featured Images
**Rationale:** Independiente de formulario; usa utilities de Fase 1.

**Delivers:** TreeProcessor extraction, Jinja2 filter, template updates, lazy loading

**Uses:** Pillow 12.2.0, Python-Markdown TreeProcessor

---

### Phase 3: Contact Form + Email Configuration
**Rationale:** Depende de Fase 1. CSRF es blocker crítico.

**Delivers:** Contact blueprint, validators, email queue, CSRF global, rate limiting, health check

**Avoids:** CSRF missing, email blocking, Gmail silent failures

---

### Phase Ordering Rationale

- **Type Hints primero** porque Models son fundación
- **Featured Images** antes de Contact Form (independiente)
- **Email Config** junto con Contact Form (acoplados)

**Critical path:** Phase 1 → Phase 3

### Research Flags

**Needs research:**
- Phase 3: Email deliverability (SPF/DKIM), rate limiting strategy

**Standard patterns:**
- Phase 1: Flask + SQLAlchemy 2.0 typing bien documentado
- Phase 2: TreeProcessor y image optimization claros

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | **HIGH** | Releases oficiales verificadas, benchmarks confirmados |
| Features | **HIGH** | Data-driven, múltiples sources convergentes |
| Architecture | **HIGH** | Docs oficiales, patterns verificados |
| Pitfalls | **HIGH** | Docs oficiales + community consensus |

**Overall confidence:** **HIGH**

### Gaps to Address

- **Image optimization tooling:** Decisión Flask-imagekit vs Pillow manual
- **Email deliverability:** Test SPF/DKIM post-MVP
- **Rate limiting:** Flask-Limiter vs Redis manual
- **Performance baseline:** Medir LCP antes/después

## Sources

### Primary (HIGH confidence)
- Flask 3.1.3 release notes
- SQLAlchemy 2.0 Migration Guide
- Pillow 12.2.0 release notes
- Flask-WTF 1.3.0 release
- W3C WCAG 2.2 specification

### Secondary (MEDIUM confidence)
- Implementation guides (Melotools, Verlua, Splitforms)
- Architecture patterns (OneUpTime, Pamelafox)
- Community sources (Stack Overflow verified)

---
*Research completed: 2026-05-20*
*Ready for roadmap: yes*
