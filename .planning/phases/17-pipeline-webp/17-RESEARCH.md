# Phase 17: Pipeline WebP - Research

**Researched:** 2026-05-21
**Domain:** Optimización de imágenes con Pillow (JPEG + WebP dual-output)
**Confidence:** HIGH

## Summary

La fase 17 extiende `utils/image_helpers.py` — hoy una función monolítica que devuelve solo JPEG — para producir **dos buffers de bytes** (JPEG + WebP) desde un único preprocesado compartido. El código actual ya implementa `_to_rgb`, thumbnail 1280px y escalera de calidad JPEG `(85→40)` con presupuesto `max_bytes=200_000`; la implementación dual debe **reutilizar ese preprocesado una sola vez** y ejecutar dos bucles de compresión independientes, porque WebP y JPEG no comparten la misma curva calidad/tamaño a igual `quality` [VERIFIED: experimento local Pillow 12.2.0].

**Decisión de API:** nueva función pública `optimize_image_variants_for_upload(...) -> OptimizedImageVariants` (dataclass congelado `jpeg` + `webp`), y mantener `optimize_image_bytes_for_upload` como wrapper delgado que devuelve solo `.jpeg` — sin cambios de firma ni de comportamiento observable para `views/admin.py` hasta la fase 18 [VERIFIED: grep — único consumidor es `views/admin.py` + tests].

WebP se guarda con `format='WEBP'`, compresión **lossy** (default), `quality` de la misma escalera, `method=4` (default Pillow ≥8.3). No usar `lossless=True` ni `alpha_quality` — la imagen ya es RGB vía `_to_rgb` [CITED: https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html#webp-saving].

**Primary recommendation:** Preprocesar una vez; escalera independiente por formato; dataclass tipado para el dual-output; wrapper retrocompatible para JPEG-only.

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Decodificar bytes de entrada | API / Backend (`utils/image_helpers`) | — | Pillow in-memory; sin I/O de disco en helper |
| Conversión RGB + thumbnail | API / Backend (`utils/image_helpers`) | — | Política de optimización centralizada |
| Escalera calidad JPEG | API / Backend (`utils/image_helpers`) | — | Misma política REQ IMG-04 / PERF-01b |
| Escalera calidad WebP | API / Backend (`utils/image_helpers`) | — | Presupuesto independiente por formato |
| Persistir `.jpg` + `.webp` | API / Backend (`views/admin.py`) | Static / CDN | **Fase 18** — fuera de alcance fase 17 |
| Entrega `<picture>` | Browser / SSR (templates) | CDN / Static | **Fase 19** — fuera de alcance fase 17 |

<user_constraints>
## User Constraints (from PROJECT.md / ROADMAP — no CONTEXT.md)

### Locked Decisions
- Extender **Pillow only** — no flask-imagekit
- **JPEG fallback obligatorio**; WebP es mejora progresiva
- **Fase 17 = helper only**; Fase 18 = persistir `.jpg` + `.webp`; Fase 19 = `<picture>`
- Presupuesto **≤200KB** para ambas variantes (PERF-01b)
- WebP RGB como JPEG: alpha → fondo blanco vía `_to_rgb` existente
- Pyright strict 0 errores en `utils/image_helpers.py`; pytest verde

### Claude's Discretion
- Forma exacta del tipo de retorno (dataclass vs NamedTuple vs tupla)
- Factorización interna (`_encode_*` helpers privados)
- Valor explícito de `method` WebP (default 4 vs omitir)
- Nombre del dataclass y de la función dual

### Deferred Ideas (OUT OF SCOPE)
- Wiring en `views/admin.py` (fase 18)
- Helper `webp_url_for_jpeg` (fase 18)
- Macro Jinja `<picture>` (fase 19)
- Re-procesar uploads históricos
- AVIF, flask-imagekit, CDN
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| PERF-01 | Pipeline genera variante WebP junto al JPEG | `optimize_image_variants_for_upload` devuelve ambos buffers; helper-level en fase 17 |
| PERF-01b | Ambas variantes ≤200KB (misma política JPEG actual) | Escalera independiente por formato con mismo `_QUALITY_LADDER` y `max_bytes` |
</phase_requirements>

## Problem

Hoy `optimize_image_bytes_for_upload` abre la imagen, convierte a RGB, aplica thumbnail 1280px y recorre la escalera JPEG hasta cumplir `max_bytes` (default 200KB) o devolver el mejor esfuerzo en calidad mínima 40:

```28:43:utils/image_helpers.py
def optimize_image_bytes_for_upload(raw: bytes, max_bytes: int = 200_000) -> bytes:
    """Redimensiona y comprime bytes de imagen a JPEG optimizado para web."""
    img = Image.open(io.BytesIO(raw))
    img = _to_rgb(img)
    resample = Image.Resampling.LANCZOS
    img.thumbnail((_MAX_DIMENSION, _MAX_DIMENSION), resample)

    best: bytes = b''
    for quality in _JPEG_QUALITY_LADDER:
        output = io.BytesIO()
        img.save(output, format='JPEG', quality=quality, optimize=True)
        best = output.getvalue()
        if len(best) <= max_bytes:
            return best

    return best
```

**Gap:** no existe variante WebP. La fase 17 debe añadirla sin romper consumidores actuales ni duplicar el costoso preprocesado (decode + RGB + resize).

## Target API

### Recomendación: función nueva + dataclass + wrapper legacy

| Elemento | Decisión | Confianza |
|----------|----------|-----------|
| Función dual | `optimize_image_variants_for_upload(raw, max_bytes=200_000) -> OptimizedImageVariants` | HIGH |
| Tipo retorno | `@dataclass(frozen=True, slots=True)` con `jpeg: bytes`, `webp: bytes` | HIGH |
| Retrocompat | `optimize_image_bytes_for_upload` delega a la dual y retorna `.jpeg` | HIGH |
| Cambios en `admin.py` | **Ninguno en fase 17** | HIGH (locked) |

**Por qué dataclass y no NamedTuple:** el proyecto no usa ninguno hoy [VERIFIED: grep utils/ y *.py], pero Pyright strict favorece dataclass con campos tipados explícitos; `frozen=True` evita mutaciones accidentales; `slots=True` acota memoria en uploads concurrentes.

**Por qué no extender el tipo de retorno de la función existente:** cambiar `bytes → OptimizedImageVariants` rompería `views/admin.py` y tests sin beneficio — el wrapper mantiene el contrato estable hasta fase 18.

**Por qué no tupla `(jpeg, webp)`:** funciona pero empeora legibilidad y type safety en fases 18–19 donde se consumen ambos campos con nombre.

### Firma propuesta (referencia para planner)

```python
@dataclass(frozen=True, slots=True)
class OptimizedImageVariants:
    """Bytes JPEG y WebP optimizados desde la misma fuente."""
    jpeg: bytes
    webp: bytes


def optimize_image_variants_for_upload(
    raw: bytes,
    max_bytes: int = 200_000,
) -> OptimizedImageVariants:
    """Redimensiona y comprime a JPEG + WebP optimizados para web."""


def optimize_image_bytes_for_upload(raw: bytes, max_bytes: int = 200_000) -> bytes:
    """Retrocompat: solo bytes JPEG."""
    return optimize_image_variants_for_upload(raw, max_bytes=max_bytes).jpeg
```

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Pillow | ≥10.0.0 (proj); **12.2.0** en `.venv` | JPEG + WebP encode/decode | Ya en `requirements.txt`; libwebp incluido [VERIFIED: `features.check('webp')` → True] |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| `dataclasses` (stdlib) | 3.11+ | `OptimizedImageVariants` | Retorno dual tipado |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Pillow dual encode | flask-imagekit | Rechazado — nueva dependencia, scope mayor |
| Dataclass | `TypedDict` | Menos ergonómico para acceso `.jpeg`/`.webp` |
| Escalera compartida (misma calidad para ambos) | Escaleras independientes | Una sola calidad puede dejar WebP >200KB mientras JPEG cumple [VERIFIED: imagen ruidosa 1280×960 q=65 WebP≈201KB vs JPEG≈139KB] |

**Installation:** ninguna — Pillow ya instalado.

## Architecture Patterns

### System Architecture Diagram

```mermaid
flowchart LR
    A[raw bytes] --> B[Image.open]
    B --> C[_to_rgb]
    C --> D[thumbnail 1280]
    D --> E[Escalera JPEG]
    D --> F[Escalera WebP]
    E --> G[jpeg bytes]
    F --> H[webp bytes]
    G --> I[OptimizedImageVariants]
    H --> I
    I --> J[optimize_image_bytes_for_upload → .jpeg only]
    I --> K[Fase 18: persist .jpg + .webp]
```

### Pattern 1: Preprocesado compartido, compresión dual

**What:** Una sola instancia `Image.Image` post-thumbnail alimenta dos bucles de `_encode_under_budget`.

**When to use:** Siempre — evita doble decode/resize (~2× CPU en upload).

**Anti-pattern:** Llamar `optimize_image_bytes_for_upload` y luego re-abrir raw para WebP.

### Pattern 2: Helper privado de escalera

**What:** Extraer `_encode_under_budget(img, *, format, max_bytes, quality_ladder, save_kwargs)` → `bytes`.

**When to use:** Eliminar duplicación entre ramas JPEG y WebP; facilitar tests unitarios del bucle si se expone indirectamente.

### Recommended Project Structure

```
utils/
└── image_helpers.py    # OptimizedImageVariants, dual API, _encode_under_budget, _to_rgb

tests/unit/utils/
└── test_image_helpers.py   # tests JPEG legacy + dual WebP
```

## Pillow WebP Details

Fuente: [Pillow WebP saving](https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html#webp-saving) [CITED]

| Parámetro | Valor recomendado | Notas |
|-----------|-------------------|-------|
| `format` | `'WEBP'` | Literal Pillow |
| `lossless` | **No establecer** (default `False`) | Lossy para fotos web; lossless ignoraría escalera de calidad |
| `quality` | Misma escalera `(85, 75, 65, 55, 45, 40)` | Renombrar constante a `_QUALITY_LADDER` (formato-agnóstica) |
| `method` | `4` (default) u omitir | Trade-off speed/quality 0–6; default 4 desde Pillow 8.3 [CITED: releasenotes 8.3] |
| `alpha_quality` | **No usar** | Imagen ya RGB sin alpha |
| `exact` | **No usar** (default `False`) | Solo relevante con transparencia |

**Magic bytes WebP:** contenedor RIFF — `data[:4] == b'RIFF'` y `data[8:12] == b'WEBP'` [VERIFIED: Pillow 12.2.0 local]. Distinto de JPEG `b'\xff\xd8'`.

**Soporte runtime:** `Pillow>=10.0.0` en requirements; `.venv` tiene 12.2.0 con libwebp activo [VERIFIED].

## Algorithm

```
1. img ← Image.open(BytesIO(raw))
2. img ← _to_rgb(img)                    # RGBA/LA/P → RGB fondo blanco
3. img.thumbnail((1280, 1280), LANCZOS)  # in-place, una vez
4. jpeg ← _encode_under_budget(img, format=JPEG, quality ladder, optimize=True)
5. webp ← _encode_under_budget(img, format=WEBP, quality ladder, method=4)
6. return OptimizedImageVariants(jpeg=jpeg, webp=webp)

_encode_under_budget:
  best ← b''
  for quality in ladder (85 → 40):
    buf ← img.save(..., quality=quality)
    best ← buf
    if len(best) <= max_bytes: return best
  return best   # best-effort si ningún escalón cumple presupuesto
```

**Política de presupuesto:** idéntica al JPEG actual — early exit al primer escalón que cumple; si ninguno, devolver el de calidad mínima (40). Fase 18 puede loguear warning si `len > max_bytes` (patrón ya existente en `admin.py`).

**Escaleras independientes:** JPEG puede salir en q=75 y WebP necesitar q=55 para ≤200KB; no sincronizar calidades.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Encode WebP | Subprocess `cwebp` | `Image.save(..., format='WEBP')` | Pure Python, ya en stack, sin shell |
| Contenedor dual | Dict ad-hoc sin tipos | `@dataclass` | Pyright strict, contrato claro fase 18 |
| Conversión alpha | Lógica nueva | `_to_rgb` existente | Comportamiento probado en producción |

## Test Strategy

Base existente: 4 tests en `tests/unit/utils/test_image_helpers.py` — todos deben seguir verdes vía wrapper [VERIFIED: pytest 4 passed].

### Casos nuevos (dual API)

| Test | Assert |
|------|--------|
| `test_variants_large_rgb_jpeg_and_webp_under_budget` | PNG/JPEG 2000×1500 → ambos `len <= 200_000`; magic JPEG + RIFF/WEBP |
| `test_variants_rgba_png_produces_valid_outputs` | Entrada RGBA PNG → JPEG `\xff\xd8` + WebP RIFF/WEBP |
| `test_variants_small_image_both_formats` | 100×100 → ambos non-empty, magic correcto |
| `test_variants_low_max_bytes_best_effort` | `max_bytes=500` → ambos >0, magic correcto (pueden exceder budget) |
| `test_legacy_wrapper_matches_variants_jpeg` | `optimize_image_bytes_for_upload(x) == optimize_image_variants_for_upload(x).jpeg` |

### Funciones auxiliares de verificación

```python
def _assert_webp(data: bytes) -> None:
    assert data[:4] == b'RIFF'
    assert data[8:12] == b'WEBP'

def _assert_jpeg(data: bytes) -> None:
    assert data.startswith(b'\xff\xd8')
```

### Comandos de verificación

```bash
.venv/bin/pytest tests/unit/utils/test_image_helpers.py -v --tb=short -q
.venv/bin/pyright utils/image_helpers.py
```

## Common Pitfalls

### Pitfall 1: Duplicar preprocesado
**What goes wrong:** Dos `Image.open` + dos thumbnails por upload.
**Why:** Llamar funciones separadas por formato.
**How to avoid:** Una función dual interna; wrapper JPEG-only delega.
**Warning signs:** Tests de rendimiento 2× más lentos; código duplica `_to_rgb`.

### Pitfall 2: Asumir WebP siempre más pequeño
**What goes wrong:** WebP >200KB en q=65 mientras JPEG cumple [VERIFIED: benchmark local].
**Why:** Curvas de compresión distintas por contenido.
**How to avoid:** Escalera independiente por formato; no reutilizar bytes JPEG para inferir calidad WebP.

### Pitfall 3: Usar lossless WebP
**What goes wrong:** Archivos enormes; escalera de `quality` no reduce tamaño como se espera.
**Why:** Malentendido de docs Pillow (`lossless=True`).
**How to avoid:** No pasar `lossless`; mantener lossy default.

### Pitfall 4: Romper retrocompat en fase 17
**What goes wrong:** Cambiar firma de `optimize_image_bytes_for_upload` o su semántica JPEG.
**Why:** Refactor agresivo sin wrapper.
**How to avoid:** Test `test_legacy_wrapper_matches_variants_jpeg`; no tocar `admin.py`.

### Pitfall 5: Pyright en dataclass + Pillow
**What goes wrong:** `reportUnknownMemberType` en kwargs de `save`.
**Why:** Stubs Pillow parciales.
**How to avoid:** Patrón actual del archivo (sin type: ignore salvo necesario); kwargs literales `quality: int`.

## Code Examples

### Dual encode (patrón verificado)

```python
# Source: [CITED: https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html#webp-saving]
# + patrón existente utils/image_helpers.py

def _encode_under_budget(
    img: Image.Image,
    *,
    fmt: str,
    max_bytes: int,
    quality_ladder: tuple[int, ...],
    extra_save_kwargs: dict[str, object] | None = None,
) -> bytes:
    extra = extra_save_kwargs or {}
    best: bytes = b''
    for quality in quality_ladder:
        output = io.BytesIO()
        img.save(output, format=fmt, quality=quality, **extra)
        best = output.getvalue()
        if len(best) <= max_bytes:
            return best
    return best

# JPEG branch: extra_save_kwargs={'optimize': True}
# WebP branch: extra_save_kwargs={'method': 4}  # opcional; 4 es default
```

### Verificación magic bytes WebP

```python
# [VERIFIED: Pillow 12.2.0 local]
assert webp_bytes[:4] == b'RIFF'
assert webp_bytes[8:12] == b'WEBP'
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Solo JPEG upload | Dual JPEG+WebP en helper | v1.5 fase 17 | WebP listo para persist fase 18 |
| flask-imagekit (research) | Pillow nativo | Decisión v1.5 | Sin deps nuevas |

**Deprecated/outdated:** flask-imagekit para este milestone — explícitamente out of scope [VERIFIED: REQUIREMENTS.md].

## Risks

| Risk | Severidad | Mitigación |
|------|-----------|------------|
| WebP >200KB tras escalera completa en imágenes extremas | Media | Best-effort q=40 + warning en fase 18 (patrón existente); no ampliar escalera sin cambio REQ |
| CI sin libwebp | Baja | Pillow wheels incluyen libwebp; verificar en CI si algún job custom |
| Regresión JPEG | Media | Wrapper + equivalencia byte-a-byte; mantener pruebas existentes |
| CPU upload +~50–100% (segundo encode) | Baja | Aceptable — preprocesado no duplicado; fase 18 es async-friendly futuro |

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python | image_helpers | ✓ | 3.11+ | — |
| Pillow + libwebp | WebP encode | ✓ | 12.2.0 (.venv) | — |
| pytest | Unit tests | ✓ | ≥8.0 | — |
| pyright | Strict utils | ✓ | pyrightconfig strict | — |

**Missing dependencies with no fallback:** ninguno.

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V5 Input Validation | Parcial | Validación de imagen real permanece en `admin.py` (`verify()`); helper asume bytes ya validados |
| V6 Cryptography | No | — |

### Known Threat Patterns

| Pattern | STRIDE | Standard Mitigación |
|---------|--------|---------------------|
| Imagen malformada / decompression bomb | DoS | Sin cambio — `verify()` en admin antes de optimizar |
| Polyglot file upload | Tampering | Extension + Pillow verify en admin (fase 18) |

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | Escalera `(85→40)` suficiente para WebP ≤200KB en casos típicos blog | Algorithm | Imágenes muy ruidosas requieran escalera extendida |
| A2 | `method=4` default es adecuado para uploads CMS | Pillow WebP | Uploads lentos si se sube a method=6 |

## Open Questions

1. **¿Renombrar `_JPEG_QUALITY_LADDER` → `_QUALITY_LADDER`?**
   - What we know: escalera se usa para ambos formatos
   - Recommendation: renombrar en fase 17 — cambio interno, clarifica intent

2. **¿Exponer `OptimizedImageVariants` en `utils/__init__.py`?**
   - What we know: proyecto no re-exporta utils
   - Recommendation: import directo desde `utils.image_helpers` (convención existente)

## References

### Primary (HIGH confidence)
- [Pillow WebP format handbook](https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html#webp-saving) — save kwargs, defaults
- `utils/image_helpers.py` — implementación JPEG actual [VERIFIED: codebase]
- `tests/unit/utils/test_image_helpers.py` — patrones de prueba [VERIFIED: codebase]
- Experimento local Pillow 12.2.0 — tamaños escalera, magic bytes, `features.check('webp')` [VERIFIED]

### Secondary (MEDIUM confidence)
- [Pillow 8.3 release notes](https://pillow.readthedocs.io/en/stable/releasenotes/8.3.0.html) — default WebP method=4

### Tertiary
- `.planning/research/FEATURES.md` — contexto producto WebP (no decisiones técnicas)

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — Pillow ya en prod, libwebp verificado
- Architecture: HIGH — extensión directa del helper existente
- Pitfalls: HIGH — benchmark local confirma escaleras independientes

**Research date:** 2026-05-21
**Valid until:** 2026-06-21 (Pillow API estable)

---

## RESEARCH COMPLETE

**Phase:** 17 - Pipeline WebP
**Confidence:** HIGH

### Key Findings
- Preprocesar una vez (`_to_rgb` + thumbnail); dos escaleras de compresión independientes para JPEG y WebP
- Nueva API `optimize_image_variants_for_upload` → dataclass `OptimizedImageVariants(jpeg, webp)`; wrapper legacy sin cambios para admin
- WebP lossy con misma escalera `(85→40)`, `method=4`; magic bytes RIFF....WEBP
- Tests existentes deben permanecer verdes; añadir ~5 casos dual + equivalencia wrapper
- No modificar `views/admin.py` en fase 17

### File Created
`.planning/phases/17-pipeline-webp/17-RESEARCH.md`

### Confidence Assessment
| Area | Level | Reason |
|------|-------|--------|
| Standard Stack | HIGH | Pillow+libwebp verificado en .venv |
| Architecture | HIGH | Patrón directo sobre código existente |
| Pitfalls | HIGH | Benchmark local + docs oficiales |

### Open Questions
- Renombrar constante escalera (recomendado, discrecional)
- Export público del dataclass (recomendado: no)

### Ready for Planning
Research complete. Planner can now create PLAN.md files.
