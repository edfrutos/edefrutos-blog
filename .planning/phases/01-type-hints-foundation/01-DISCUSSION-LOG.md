# Phase 1: Type Hints Foundation - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-20
**Phase:** 1-Type Hints Foundation
**Areas discussed:** Type checker & config, Orden de implementación, Funciones ambiguas

---

## Type checker & config

| Option | Description | Selected |
|--------|-------------|----------|
| Pyright (Recomendado) | 97.8% conformance, Flask migró oficialmente. Research lo recomienda. | ✓ |
| mypy | Más conocido, 58.3% conformance pero ecosistema maduro. | |
| Ambos | Usar ambos en paralelo | |

**User's choice:** Pyright
**Notes:** Consistente con research findings y migración oficial de Flask

| Option | Description | Selected |
|--------|-------------|----------|
| --strict (Recomendado) | Máximo enforcement desde día 1. Research recomienda --warn-return-any. Más trabajo inicial pero previene deuda. | ✓ |
| Standard | Balance entre rigor y pragmatismo. Menos warnings iniciales. | |
| Basic | Mínimo enforcement, gradualmente aumentar. | |

**User's choice:** --strict
**Notes:** Alineado con core value del proyecto (código confiable)

| Option | Description | Selected |
|--------|-------------|----------|
| CI bloqueante (Recomendado) | Type checking bloquea merges con warnings. Garantiza zero warnings en main. | ✓ |
| CI advisory | CI reporta pero no bloquea. Team decide si mergear con warnings. | |
| Solo local | Local-only por ahora, agregar CI después. | |

**User's choice:** CI bloqueante
**Notes:** Enforcement estricto desde el inicio

| Option | Description | Selected |
|--------|-------------|----------|
| Documentado (Recomendado) | Solo con comentario explicando por qué es necesario y issue tracking. | ✓ |
| Cero tolerancia | Nunca usar type: ignore. Refactorizar o usar Union types. | |
| Pragmático | Permitir libremente donde simplifique. | |

**User's choice:** Documentado
**Notes:** Balance entre pragmatismo y accountability

---

## Orden de implementación

| Option | Description | Selected |
|--------|-------------|----------|
| Models → Utils → Views (Recomendado) | Models son la fundación. Si models están tipados, todo lo que los usa se beneficia. | ✓ |
| High-impact primero | Empezar con lo más usado. Maximiza impacto visible rápido. | |
| Todo a la vez | Hacer todo junto en un PR grande. | |

**User's choice:** Models → Utils → Views
**Notes:** Approach incremental, fundación primero

| Option | Description | Selected |
|--------|-------------|----------|
| Ambos models (Recomendado) | User y Post juntos. Son solo 2 modelos, manejable en un PR. | ✓ |
| User → Post | User primero (tiene más lógica), luego Post. | |
| Tú decides | Tú decides el orden | |

**User's choice:** Ambos models
**Notes:** PR size manejable, 2 modelos completan fundación

| Option | Description | Selected |
|--------|-------------|----------|
| Todos los utils (Recomendado) | mail.py, wxr.py, logging_config.py en un PR. Son archivos pequeños. | ✓ |
| mail.py → resto | mail.py primero (más usado), luego resto. | |
| Tú decides | Tú decides | |

**User's choice:** Todos los utils
**Notes:** Archivos pequeños, natural agrupar

| Option | Description | Selected |
|--------|-------------|----------|
| Todos los views | main.py, auth.py, admin.py, api.py en un PR. Completa la fase. | |
| Simples → Complejos (Recomendado) | main y api (simples) → auth y admin (complejos) | ✓ |
| Por blueprint | Por blueprint individual (4 PRs) | |
| Tú decides | Tú decides | |

**User's choice:** Simples → Complejos
**Notes:** Risk mitigation, valida patterns en código simple primero

---

## Funciones ambiguas

| Option | Description | Selected |
|--------|-------------|----------|
| Early return pattern (Recomendado) | if value is None: return early. Explícito, type-safe. | ✓ |
| Assertions | assert value is not None. Falla fuerte si es None. | |
| Defaults | value or default. Usa defaults cuando sea None. | |
| Tú decides | Tú decides según caso | |

**User's choice:** Early return pattern
**Notes:** Explícito y seguro, evita None propagation

| Option | Description | Selected |
|--------|-------------|----------|
| Union explícito (Recomendado) | Union[A, B] explícito. Type checker entiende ambos casos. | ✓ |
| Refactorizar | Refactorizar para que retorne un solo tipo siempre. | |
| Tú decides | Tú decides según complejidad | |

**User's choice:** Union explícito
**Notes:** Type checker puede validar todos los casos

| Option | Description | Selected |
|--------|-------------|----------|
| Crear helpers (Recomendado) | Funciones como unwrap(), get_or_default() para casos comunes. | ✓ |
| No helpers | Inline patterns everywhere. No helpers. | |
| Tú decides | Tú decides según uso | |

**User's choice:** Crear helpers
**Notes:** Reduce boilerplate, patterns reutilizables

| Option | Description | Selected |
|--------|-------------|----------|
| Wrappers tipados (Recomendado) | Wrappers tipados: typed_flash(msg: str), typed_redirect(url: str). | ✓ |
| As-is | Usar as-is, dejar que Pyright infiera. | |
| Tú decides | Tú decides | |

**User's choice:** Wrappers tipados
**Notes:** Type safety completo en Flask patterns

---

## Claude's Discretion

- Gaps de librerías (db.relationship() typing bugs, etc.) — Claude decide approach (type: ignore documentado o workarounds) según el caso

## Deferred Ideas

None — todas las ideas discutidas están dentro del scope de la fase
