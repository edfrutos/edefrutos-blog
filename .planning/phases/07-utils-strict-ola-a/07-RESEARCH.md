# Phase 7 Research — Utils strict (Ola A)

**Researched:** 2026-05-20  
**Source:** `.planning/intel/PYRIGHT-ROLLOUT.md`, simulación local `pyright` con `strict[]` + sin bloque `utils/`

## Hallazgos

| Archivo | Errores strict (simulado) | Notas |
|---------|---------------------------|--------|
| `utils/rate_limit.py` | 0 | Ya listo; un `# type: ignore[return-value]` en decorator — revisar si eliminable |
| `utils/markdown_helpers.py` | 0 | Ya listo |
| `utils/mail.py` | ~44 | `current_app`, `Message`, `User` queries, `dict[str, Any]` en health |
| `utils/wxr.py` | ~51 | `list[Any]`, `ElementTree` unknown members, `list` de fragmentos XML |

## Enfoque recomendado (alineado con CONTEXT)

1. Añadir pequeños a `strict[]` primero (valida pipeline CI).
2. `mail.py`: `cast(Flask, current_app._get_current_object())`; tipar retornos; stubs `flask_mail` si faltan miembros.
3. `wxr.py`: `list[Post]` en API; `list[str]` para acumulador XML; `cast` en nodos ET donde Pyright no infiere.
4. Último commit: quitar `executionEnvironments` con `root: "utils"` (views sigue relajado).

## Comandos de verificación

```bash
pyright utils/<archivo>.py          # antes de añadir a strict[]
pyright                             # CI equivalente (views aún relajados)
pytest tests/ --cov-fail-under=70   # sin regresión
```

## Riesgos

- Cambiar firma `generate_wxr(posts: list[Post])` — solo `views/admin.py` llama; posts ya vienen de query ORM.
- No eliminar bloque `views/` en esta fase.
