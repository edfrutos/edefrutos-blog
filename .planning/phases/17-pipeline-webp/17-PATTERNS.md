# Phase 17: Pipeline WebP — Pattern Map

**Mapped:** 2026-05-21  
**Files analyzed:** 2 (nuevos/modificados en alcance de fase)  
**Analogs found:** 2 / 2 (con matices: dataclass sin precedente en repo)

## Resumen ejecutivo

La fase 17 **extiende in-place** `utils/image_helpers.py` y `tests/unit/utils/test_image_helpers.py` — no crea módulos nuevos. El analog más cercano para la lógica de compresión es **el propio archivo actual** (JPEG + `_to_rgb` + escalera). Para tests, el analog exacto es la batería de 4 tests ya en `tests/unit/utils/test_image_helpers.py` (helper `_image_bytes`, magic JPEG, sin fixture `app`). El único patrón sin precedente en el repo es el **dataclass** de retorno dual; conviene copiar convenciones de tipado de `utils/url_safe.py` y `utils/markdown_helpers.py` (`from __future__ import annotations`) y el estilo de helpers privados de `_to_rgb`.

**Consumidor downstream (no tocar en fase 17):** `views/admin.py` sigue importando solo `optimize_image_bytes_for_upload` — el wrapper legacy debe preservar bytes JPEG idénticos.

---

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `utils/image_helpers.py` | utility | file-I/O + transform | `utils/image_helpers.py` (estado actual) | exact |
| `tests/unit/utils/test_image_helpers.py` | unit-tests | file-I/O | `tests/unit/utils/test_image_helpers.py` (estado actual) | exact |

**Analogs secundarios (referencia cruzada):**

| Archivo | Rol en fase 17 |
|---------|----------------|
| `views/admin.py` (upload EasyMDE) | Consumidor JPEG-only; patrón verify + optimize + warning over-budget (fase 18 persistirá dual) |
| `views/auth.py` (avatar) | Pillow in-memory thumbnail + `save(JPEG)` — sin escalera ni dual-output |
| `tests/integration/test_functional.py` | Generación Pillow+`BytesIO` para uploads HTTP |
| `tests/unit/utils/test_markdown_helpers.py` | `@pytest.mark.parametrize` para casos borde (opcional en nuevos tests) |
| `.planning/milestones/v1.1-phases/05-cobertura-unitaria/05-PATTERNS.md` | Sección `test_image_helpers` — baseline fase 5 |

---

## Pattern Assignments

### `utils/image_helpers.py` (utility, file-I/O + transform)

**Analog primario:** `utils/image_helpers.py` (extensión directa)  
**Analog secundario:** `views/admin.py` (flujo upload), `views/auth.py` (Pillow sin escalera)

#### Imports y docstring de módulo (líneas 1-5)

Copiar estructura actual; añadir `dataclasses`:

```1:5:utils/image_helpers.py
"""Utilidades de optimización de imágenes para uploads del CMS."""

import io

from PIL import Image
```

**Patrón objetivo** (añadir sin romper orden del proyecto):

```python
from __future__ import annotations

import io
from dataclasses import dataclass

from PIL import Image
```

(`from __future__ import annotations` alineado con `utils/markdown_helpers.py`, `utils/url_safe.py`.)

#### Constantes y helper privado `_to_rgb` (líneas 7-25)

Renombrar `_JPEG_QUALITY_LADDER` → `_QUALITY_LADDER` (discreción RESEARCH); **no cambiar** semántica de `_to_rgb`:

```7:25:utils/image_helpers.py
# Calidades JPEG en orden descendente hasta mínimo 40 (REQ IMG-04)
_JPEG_QUALITY_LADDER = (85, 75, 65, 55, 45, 40)
_MAX_DIMENSION = 1280


def _to_rgb(img: Image.Image) -> Image.Image:
    """Convierte modos con alpha o paleta a RGB con fondo blanco."""
    if img.mode in ('RGBA', 'LA', 'P'):
        rgb_img = Image.new('RGB', img.size, (255, 255, 255))
        if img.mode == 'RGBA':
            rgb_img.paste(img, mask=img.split()[-1])
        elif img.mode == 'LA':
            rgb_img.paste(img.convert('RGBA'), mask=img.split()[-1])
        else:
            rgb_img.paste(img.convert('RGBA'))
        return rgb_img
    if img.mode != 'RGB':
        return img.convert('RGB')
    return img
```

#### Core pattern: escalera de compresión JPEG (líneas 28-43)

Extraer a `_encode_under_budget`; la función pública actual pasa a ser wrapper:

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

**Patrón a factorizar** (mismo bucle, dos ramas `format`):

```python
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
```

- Rama JPEG: `extra_save_kwargs={'optimize': True}`
- Rama WebP: `extra_save_kwargs={'method': 4}` u omitir (default Pillow)

#### Preprocesado compartido (dual API)

Una sola apertura + `_to_rgb` + `thumbnail` antes de las dos escaleras:

```python
def optimize_image_variants_for_upload(
    raw: bytes,
    max_bytes: int = 200_000,
) -> OptimizedImageVariants:
    """Redimensiona y comprime a JPEG + WebP optimizados para web."""
    img = Image.open(io.BytesIO(raw))
    img = _to_rgb(img)
    img.thumbnail((_MAX_DIMENSION, _MAX_DIMENSION), Image.Resampling.LANCZOS)

    jpeg = _encode_under_budget(
        img,
        fmt='JPEG',
        max_bytes=max_bytes,
        quality_ladder=_QUALITY_LADDER,
        extra_save_kwargs={'optimize': True},
    )
    webp = _encode_under_budget(
        img,
        fmt='WEBP',
        max_bytes=max_bytes,
        quality_ladder=_QUALITY_LADDER,
        extra_save_kwargs={'method': 4},
    )
    return OptimizedImageVariants(jpeg=jpeg, webp=webp)
```

#### Dataclass de retorno (sin analog en repo)

**No hay** `@dataclass` en ningún `.py` del proyecto [VERIFIED: grep]. Copiar estilo de tipado estricto de utils existentes:

```python
@dataclass(frozen=True, slots=True)
class OptimizedImageVariants:
    """Bytes JPEG y WebP optimizados desde la misma fuente."""
    jpeg: bytes
    webp: bytes
```

- No re-exportar en `utils/__init__.py` (convención: import directo desde `utils.image_helpers`).
- Pyright strict: campos `bytes` explícitos; `quality: int` en el bucle; evitar `# type: ignore` salvo bloqueo real con stubs Pillow.

#### Wrapper retrocompatible (líneas 28-43 → delegación)

```python
def optimize_image_bytes_for_upload(raw: bytes, max_bytes: int = 200_000) -> bytes:
    """Retrocompat: solo bytes JPEG."""
    return optimize_image_variants_for_upload(raw, max_bytes=max_bytes).jpeg
```

**Anti-pattern:** duplicar `Image.open` + thumbnail en wrapper y en función dual.

#### Consumidor admin (referencia, no modificar fase 17)

```365:377:views/admin.py
    max_optimized = _cfg_int('UPLOAD_OPTIMIZED_MAX_BYTES', 200_000)
    try:
        optimized = optimize_image_bytes_for_upload(raw_bytes, max_bytes=max_optimized)
    except Exception as e:
        logger.error("image_optimize_failed", error=str(e))
        return jsonify({'error': 'No se pudo procesar la imagen'}), 400

    if len(optimized) > max_optimized:
        logger.warning(
            "image_optimize_over_budget",
            optimized_bytes=len(optimized),
            max_bytes=max_optimized,
        )
```

Fase 18 podrá aplicar el mismo warning por campo (`jpeg` / `webp`) al persistir ambos.

#### Analog parcial: avatar auth (sin escalera)

```198:209:views/auth.py
    # Convertir a RGB (por si es RGBA/P) y redimensionar a máx 400×400
    img = img.convert('RGB')
    img.thumbnail((400, 400), Image.Resampling.LANCZOS)

    # Guardar siempre como JPEG
    ...
    buf = io.BytesIO()
    img.save(buf, format='JPEG', quality=88, optimize=True)
```

**No copiar** `convert('RGB')` en lugar de `_to_rgb` — el helper CMS usa fondo blanco con alpha; mantener `_to_rgb`.

---

### `tests/unit/utils/test_image_helpers.py` (unit-tests, file-I/O)

**Analog primario:** `tests/unit/utils/test_image_helpers.py` (extensión)  
**Analog secundario:** `05-PATTERNS.md` sección image_helpers; `tests/integration/test_functional.py` (Pillow)

#### Imports y helper de fixtures (líneas 1-26)

```1:26:tests/unit/utils/test_image_helpers.py
"""Tests unitarios de image_helpers."""

from __future__ import annotations

import io

from PIL import Image

from utils.image_helpers import optimize_image_bytes_for_upload


def _image_bytes(
    width: int,
    height: int,
    mode: str = 'RGB',
    fmt: str = 'JPEG',
) -> bytes:
    img = Image.new(mode, (width, height), color=(100, 120, 140))
    buf = io.BytesIO()
    if fmt == 'JPEG':
        if mode != 'RGB':
            img = img.convert('RGB')
        img.save(buf, format='JPEG')
    else:
        img.save(buf, format=fmt)
    return buf.getvalue()
```

**Patrón objetivo:** importar también `optimize_image_variants_for_upload`; añadir aserciones WebP:

```python
def _assert_jpeg(data: bytes) -> None:
    assert data.startswith(b'\xff\xd8')


def _assert_webp(data: bytes) -> None:
    assert data[:4] == b'RIFF'
    assert data[8:12] == b'WEBP'
```

#### Tests legacy JPEG (mantener verdes — líneas 29-53)

```29:53:tests/unit/utils/test_image_helpers.py
def test_large_rgb_jpeg_under_max_bytes():
    raw = _image_bytes(2000, 1500)
    out = optimize_image_bytes_for_upload(raw, max_bytes=200_000)
    assert out.startswith(b'\xff\xd8')
    assert len(out) <= 200_000


def test_rgba_converts_to_jpeg():
    raw = _image_bytes(400, 300, mode='RGBA', fmt='PNG')
    out = optimize_image_bytes_for_upload(raw)
    assert out.startswith(b'\xff\xd8')


def test_small_image_still_jpeg():
    raw = _image_bytes(100, 100)
    out = optimize_image_bytes_for_upload(raw)
    assert out.startswith(b'\xff\xd8')
    assert len(out) > 0


def test_low_max_bytes_returns_best_effort_jpeg():
    raw = _image_bytes(800, 600)
    out = optimize_image_bytes_for_upload(raw, max_bytes=500)
    assert out.startswith(b'\xff\xd8')
    assert len(out) > 0
```

**Regla:** no cambiar asserts de los 4 tests; el wrapper debe seguir cumpliéndolos.

#### Tests nuevos dual API (patrón espejo de los 4 existentes)

| Test | Basado en | Assert clave |
|------|-----------|--------------|
| `test_variants_large_rgb_jpeg_and_webp_under_budget` | `test_large_rgb_jpeg_under_max_bytes` | `len(v.jpeg) <= 200_000`, `len(v.webp) <= 200_000`, magic ambos |
| `test_variants_rgba_png_produces_valid_outputs` | `test_rgba_converts_to_jpeg` | RGBA PNG → JPEG + WebP válidos |
| `test_variants_small_image_both_formats` | `test_small_image_still_jpeg` | ambos non-empty + magic |
| `test_variants_low_max_bytes_best_effort` | `test_low_max_bytes_returns_best_effort_jpeg` | ambos >0; pueden exceder budget |
| `test_legacy_wrapper_matches_variants_jpeg` | — (nuevo) | `optimize_image_bytes_for_upload(x) == optimize_image_variants_for_upload(x).jpeg` |

Ejemplo de prueba dual (composición sobre analog existente):

```python
def test_variants_large_rgb_jpeg_and_webp_under_budget():
    raw = _image_bytes(2000, 1500)
    variants = optimize_image_variants_for_upload(raw, max_bytes=200_000)
    _assert_jpeg(variants.jpeg)
    _assert_webp(variants.webp)
    assert len(variants.jpeg) <= 200_000
    assert len(variants.webp) <= 200_000
```

#### Generación Pillow (integración — analog parcial)

```79:83:tests/integration/test_functional.py
        img = Image.new('RGB', (200, 150), color=(102, 126, 234))
        buf = io.BytesIO()
        img.save(buf, 'JPEG')
        buf.seek(0)
```

Los unitarios usan `_image_bytes` y devuelven `bytes` directamente — **no** `seek(0)` ni cliente HTTP.

#### Parametrize (opcional)

Si se agrupan magic bytes o modos, seguir `tests/unit/utils/test_markdown_helpers.py`:

```15:28:tests/unit/utils/test_markdown_helpers.py
@pytest.mark.parametrize(
    'content,expected',
    [
        (None, None),
        ('', None),
        ...
    ],
)
def test_extract_first_markdown_image_url(content, expected):
    assert extract_first_markdown_image_url(content) == expected
```

Para fase 17, funciones `test_*` sueltas (como los 4 actuales) son suficientes y consistentes.

#### Sin fixture `app`

Confirmado en implementación actual y en `05-PATTERNS.md`: solo bytes en memoria; no tocar `tests/unit/conftest.py`.

---

## Shared Patterns

### Pyright strict en `utils/image_helpers.py`

**Source:** `pyrightconfig.json` + `.planning/intel/PYRIGHT-ROLLOUT.md`  
**Apply to:** `utils/image_helpers.py`

```19:22:pyrightconfig.json
  "strict": [
    "models",
    "config",
    "utils/image_helpers.py",
```

Verificación obligatoria post-cambio:

```bash
.venv/bin/pyright utils/image_helpers.py
.venv/bin/pytest tests/unit/utils/test_image_helpers.py -v --tb=short -q
```

### Helpers privados con prefijo `_`

**Source:** `utils/image_helpers.py` (`_to_rgb`), `utils/wxr.py`, `utils/mail.py`  
**Apply to:** `_encode_under_budget`, mantener `_to_rgb`

Convención del proyecto: funciones internas con docstring una línea en español cuando el comportamiento no es obvio.

### Optimización in-memory (sin disco en helper)

**Source:** `utils/image_helpers.py`  
**Apply to:** dual encode

`Image.open(io.BytesIO(raw))` → procesar → `BytesIO` → `getvalue()`; sin `open()` a rutas.

### Política de presupuesto ≤200KB

**Source:** `utils/image_helpers.py` + `views/admin.py`  
**Apply to:** escaleras **independientes** JPEG y WebP

- Early exit en primer `quality` que cumple `max_bytes`
- Si ninguno cumple, devolver mejor esfuerzo en calidad mínima (40)
- No sincronizar calidad entre formatos

### Docstrings y módulos de prueba en español

**Source:** `tests/unit/utils/test_image_helpers.py`, `tests/unit/utils/__init__.py`

```1:1:tests/unit/utils/__init__.py
"""Tests unitarios de utilidades."""
```

### Imports de utils en tests

**Source:** convención fase 5

```python
from utils.image_helpers import (
    optimize_image_bytes_for_upload,
    optimize_image_variants_for_upload,
)
```

Sin re-export desde `utils/__init__.py`.

---

## No Analog Found

| Elemento | Role | Data Flow | Reason |
|----------|------|-----------|--------|
| `OptimizedImageVariants` (`@dataclass`) | type container | transform | Primer dataclass del repo; seguir RESEARCH fase 17 + tipado strict de utils |
| Encode WebP (`format='WEBP'`) | encode branch | file-I/O | No hay otro uso de WebP en código Python; solo RESEARCH + docs Pillow |
| Tests magic RIFF/WEBP | assertion helper | file-I/O | Solo magic JPEG (`\xff\xd8`) en tests actuales; nuevos helpers `_assert_webp` sin precedente |

Para dataclass y WebP, el planner debe priorizar `17-RESEARCH.md` sobre analogs inexistentes.

---

## Riesgos y diferencias respecto a analogs

1. **Regresión JPEG:** wrapper debe delegar a dual; prueba de equivalencia legacy (nombre en PLAN 17-01) obligatoria.
2. **Escaleras independientes:** no reutilizar calidad JPEG para WebP — benchmark RESEARCH demuestra divergencia de tamaño.
3. **Dataclass nuevo:** ejecutar `pyright` en el archivo; si `img.save(**extra)` dispara `reportUnknownMemberType`, usar kwargs tipados explícitos (`quality: int`) como en el bucle actual.
4. **Tests legacy:** los 4 tests existentes son contrato de retrocompat; no sustituir por tests solo-dual.
5. **admin.py:** cero cambios en fase 17 — evitar importar `OptimizedImageVariants` en views hasta fase 18.

---

## Metadata

**Analog search scope:** `utils/`, `views/admin.py`, `views/auth.py`, `tests/unit/utils/`, `tests/integration/test_functional.py`, `pyrightconfig.json`, `.planning/milestones/v1.1-phases/05-cobertura-unitaria/05-PATTERNS.md`, `.planning/intel/PYRIGHT-ROLLOUT.md`  
**Files scanned:** 14  
**Pattern extraction date:** 2026-05-21  
**RESEARCH.md:** `17-RESEARCH.md` (HIGH confidence)

---

## PATTERN MAPPING COMPLETE

**Phase:** 17 - Pipeline WebP  
**Files classified:** 2  
**Analogs found:** 2 / 2 (dataclass/WebP sin precedente documentado en «No Analog Found»)

### Coverage
- Files with exact analog: 2 (`image_helpers.py`, `test_image_helpers.py` — extensión in-place)
- Files with role-match analog: 0 (como archivos nuevos)
- Files with no analog: 0 archivos; 3 elementos internos sin precedente (dataclass, WebP encode, asserts RIFF)

### Key Patterns Identified
- Extender `image_helpers.py` in-place: `_to_rgb` + thumbnail una vez; `_encode_under_budget` para JPEG y WebP con escaleras independientes
- `optimize_image_variants_for_upload` → `OptimizedImageVariants`; wrapper `optimize_image_bytes_for_upload` → `.jpeg` sin cambiar admin
- Tests: conservar 4 casos legacy; añadir ~5 tests dual + `_assert_jpeg` / `_assert_webp`; sin fixture `app`
- Gate: `pyright utils/image_helpers.py` + pytest del módulo de tests

### File Created
`.planning/phases/17-pipeline-webp/17-PATTERNS.md`

### Ready for Planning
Pattern mapping complete. Planner can now reference analog patterns in PLAN.md files.
