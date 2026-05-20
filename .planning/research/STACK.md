# Stack Research

**Domain:** Flask Blog CMS con Type Hints, Featured Images, Contact Form y Email
**Researched:** 2026-05-20
**Confidence:** HIGH

## Recommended Stack

### Core Technologies

| Technology | Version | Purpose | Why Recommended |
|------------|---------|---------|-----------------|
| Flask | 3.1.3 | Web framework | Latest security release (Feb 2026) fixing session access vulnerability. Includes native type annotations since 2.0 — no external type stubs needed. |
| Flask-SQLAlchemy | 3.1.1+ | ORM integration | Stable release requiring SQLAlchemy >=2.0.16. Compatible con type hints modernos. |
| Pillow | 12.2.0 | Image processing | Released April 2026. Lazy plugin loading hace `open` 2.3-15.6x más rápido. Critical security fixes para FITS, PSD, PDF parsing. EXIF support mejorado. |
| Flask-WTF | 1.3.0 | Form validation & CSRF | Latest release (April 2026) con Python 3.14 support. Memory-efficient file uploads. Built-in CSRF, reCAPTCHA support. Reemplaza validación manual. |
| Flask-Mail | 0.10.0+ | Email sending | Ya está en tu stack — perfectamente funcional para Gmail App Password con configuración SMTP estándar. |

### Type Checking Infrastructure

| Tool | Version | Purpose | Why Recommended |
|------|---------|---------|-----------------|
| **Pyright** | 1.1.409 | Type checker (primary) | **RECOMENDADO.** 97.8% conformance con Python typing spec vs mypy 58.3%. Flask migró de mypy a pyright en v3.0.3. Checks unannotated code via inference. Mejor para editor integration (VS Code Pylance). |
| mypy | 2.1.0 | Type checker (alternative) | Válido si ya usas mypy. Versión 2.0 agregó parallel checking (5x speedup con 8 workers). 40% más rápido que pyright en benchmarks. Viable para CI pipeline. No urgencia para migrar si funciona. |

**Decisión:** Pyright para nuevos proyectos. Mypy si ya existe infraestructura. Ambos son válidos en 2026.

### Supporting Libraries

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| flask-imagekit | 1.0.3 | Image optimization + WebP | **Opcional pero recomendado.** Auto-genera 6 variants (JPEG + WebP × 3 tamaños: 150px, 400px, 800px). Reduce 5MB → 200KB. EXIF auto-rotation. Útil para featured images. |
| WTForms | Latest | Form library (dependency de Flask-WTF) | Se instala automáticamente con Flask-WTF. Proporciona validators como `Email()`, `Length()`, `DataRequired()`. |
| email-validator | Latest | Email validation | Requerido por WTForms `Email()` validator. Instalar explícitamente: `pip install email-validator`. |

### Development Tools

| Tool | Purpose | Notes |
|------|---------|-------|
| Pyright | Type checking en editor + CI | Configurar en `pyrightconfig.json` o `pyproject.toml`. Integrado en VS Code vía Pylance. |
| mypy | Type checking alternativo | Si usas mypy: `mypy --num-workers 8` para parallel checking. Configurar en `mypy.ini` o `pyproject.toml`. |
| Flask Dev Server | Development | Nunca en producción. Usa Gunicorn (ya configurado). |

## Installation

```bash
# Core dependencies (actualizar versions existentes)
pip install Flask==3.1.3
pip install Flask-SQLAlchemy==3.1.1
pip install Pillow==12.2.0

# Nuevas capacidades
pip install Flask-WTF==1.3.0
pip install email-validator  # Requerido por WTForms Email validator

# Type checking (elegir UNO)
pip install pyright==1.1.409  # RECOMENDADO
# O
pip install mypy==2.1.0       # Alternativa válida

# Opcional: Image optimization moderna
pip install flask-imagekit==1.0.3

# Actualizar requirements.txt después
pip freeze > requirements.txt
```

## What NOT to Use

| Avoid | Why | Use Instead |
|-------|-----|-------------|
| **types-Flask** | Obsoleto. Flask 2.0+ incluye type annotations nativas. Instalar types-Flask causa conflictos. | Flask 3.1.3 (annotations incluidas) |
| **Flask-Mail sin App Password** | Gmail bloqueó autenticación con password regular desde Mayo 2025. Auth falla con error 535. | Gmail App Password + 2FA habilitada |
| **Port 587 con USE_SSL=True** | Configuración incorrecta. Port 587 usa STARTTLS (USE_TLS=True), no SSL directo. | Port 465 + USE_SSL=True (recomendado) o Port 587 + USE_TLS=True |

## Sources

### Authoritative (HIGH confidence)
- Flask 3.1.3 release notes — https://flask.palletsprojects.com/en/stable/changes/
- Flask GitHub issue #5537 (pyright adoption) — https://github.com/pallets/flask/issues/5537
- Pyright 1.1.409 PyPI — https://pypi.org/project/pyright/
- Pillow 12.2.0 release notes — https://pillow.readthedocs.io/en/stable/releasenotes/12.2.0.html
- Flask-WTF 1.3.0 release — https://github.com/pallets-eco/flask-wtf/releases/tag/v1.3.0

---
*Stack research for: Flask Blog CMS Improvements*
*Researched: 2026-05-20*
*Confidence: HIGH (core stack), MEDIUM (optional libraries)*
