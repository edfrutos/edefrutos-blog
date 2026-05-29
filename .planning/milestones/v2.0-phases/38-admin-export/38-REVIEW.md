---
phase: 38-admin-export
reviewed: 2026-05-29T14:00:00Z
depth: standard
files_reviewed: 4
files_reviewed_list:
  - static/css/app.css
  - static/js/admin-export.js
  - templates/admin/export.html
  - tests/unit/views/test_admin_export_template.py
findings:
  critical: 0
  warning: 4
  info: 3
  total: 7
status: issues_found
---

# Phase 38: Code Review Report

**Reviewed:** 2026-05-29T14:00:00Z
**Depth:** standard
**Files Reviewed:** 4
**Status:** issues_found

## Summary

Revisión de la migración UI de exportación admin (template, CSS Admin Export, `admin-export.js`, tests UI-07). La mitigación de **Pitfall 2** (`exportBlocked` + `data-export-blocked` en el callback del timeout) está implementada correctamente: con `total == 0` el timeout no re-habilita el botón. Quedan avisos en guardas cliente (Enter sin `preventDefault`), GET con efecto secundario (alcance acordado sin backend), acumulación de timers, y un hueco de `:focus-visible` en `summary`. No hay hallazgos críticos de seguridad en los archivos del alcance.

## Critical Issues

_Ninguno._

## Warnings

### WR-01: Guarda vacía — Enter envía el formulario aunque el submit esté `disabled`

**File:** `static/js/admin-export.js:47-58`, `templates/admin/export.html:32-111`

**Issue:** Con `total == 0`, el botón lleva `disabled` y `data-export-blocked="true"`. El manejador `submit` hace `return` si `submit.disabled || exportBlocked`, pero **no** llama a `event.preventDefault()`. En HTML5, pulsar Enter en `site_url` / `site_title` puede enviar el formulario GET aunque el botón esté deshabilitado. El backend redirige con flash (`export_download` sin posts), pero la guarda visual/JS no bloquea la navegación.

**Fix:**
```javascript
form.addEventListener('submit', function (event) {
    if (submit.disabled || exportBlocked) {
        event.preventDefault();
        return;
    }
    // ... loading + timeout
});
```

### WR-02: Formulario GET con descarga — parámetros en URL e historial

**File:** `templates/admin/export.html:32`, `views/admin.py:439-477` (referencia, sin cambios en fase)

**Issue:** `method="GET"` hacia `admin.export_download` expone `filter`, `site_url` y `site_title` en la barra de direcciones, historial, logs de proxy y posible `Referer`. La ruta sigue protegida por `@admin_required` (aceptado en plan T-38-12 / D-25). Riesgo: fuga de metadatos del sitio destino, no bypass de auth.

**Fix:** Documentar en DEPLOY/README; migración futura a POST + token CSRF si se endurece el modelo de amenazas (fuera de alcance fase 38).

### WR-03: Timeouts apilados en reenvíos del formulario

**File:** `static/js/admin-export.js:47-57`

**Issue:** Cada `submit` válido programa un `setTimeout` de 30s sin cancelar el anterior. Si el usuario reintenta antes de 30s (p. ej. descarga lenta o navegación parcial), varios callbacks pueden restaurar el botón en orden impredecible o dejar `aria-busy` inconsistente.

**Fix:**
```javascript
var resetTimer = null;
form.addEventListener('submit', function (event) {
    if (submit.disabled || exportBlocked) {
        event.preventDefault();
        return;
    }
    if (resetTimer) window.clearTimeout(resetTimer);
    submit.disabled = true;
    submit.textContent = LOADING_LABEL;
    submit.setAttribute('aria-busy', 'true');
    resetTimer = window.setTimeout(function () {
        resetTimer = null;
        if (exportBlocked) return;
        submit.disabled = false;
        submit.textContent = SUBMIT_LABEL;
        submit.removeAttribute('aria-busy');
    }, TIMEOUT_MS);
});
```

### WR-04: Falta `:focus-visible` en `summary` de instrucciones

**File:** `static/css/app.css:1692-1696`, `38-UI-SPEC.md` (contrato a11y)

**Issue:** El contrato exige `:focus-visible` en el `summary` de `.export-instructions`. Solo hay estilos de cursor/peso; no hay regla equivalente a `.btn:focus-visible` / `input:focus-visible`.

**Fix:**
```css
.export-instructions summary:focus-visible {
    outline: 2px solid var(--primary);
    outline-offset: 2px;
}
```

## Info

### IN-01: Pitfall 2 (timeout) — implementación correcta; defensa en profundidad opcional

**File:** `static/js/admin-export.js:35-57`

**Issue:** El callback del timeout comprueba `exportBlocked` antes de re-habilitar, alineado con D-19 y plan 38-02. Si en el futuro se quitara `data-export-blocked` pero se mantuviera solo `disabled`, un envío forzado (devtools) podría pasar la línea 48 tras quitar `disabled`, activar loading y el timeout **sí** re-habilitaría en blog vacío. Hoy template y test fijan ambos atributos.

**Fix:** En el timeout, re-leer `submit.getAttribute('data-export-blocked') === 'true'` o `submit.hasAttribute('disabled')` antes de restaurar.

### IN-02: Estado de carga sin anuncio para lectores de pantalla

**File:** `static/js/admin-export.js:50-51`, `templates/admin/export.html:106-109`

**Issue:** `aria-busy="true"` en el botón es correcto; no hay `aria-live` ni `aria-describedby` que relacione el aviso `.admin-export-warning` con el submit deshabilitado. Usuarios de SR pueden no entender por qué no pueden exportar.

**Fix:** Añadir `aria-describedby="export-empty-warning"` al botón cuando `total == 0` y `id="export-empty-warning"` en el banner.

### IN-03: Tests no cubren comportamiento JS (timeout, Enter, loading)

**File:** `tests/unit/views/test_admin_export_template.py`

**Issue:** Los 5 tests validan HTML estático (sin `style=`, `data-export-blocked`, script externo). No hay aserciones sobre `preventDefault`, acumulación de timers ni estado post-timeout.

**Fix:** Tests E2E con Playwright o tests JS unitarios si el proyecto los adopta; mínimo documentar UAT manual en verificación de fase.

---

## Focus Areas (requested)

| Área | Veredicto |
|------|-----------|
| Empty guard + timeout | **OK** con `exportBlocked`; bypass residual vía Enter (WR-01), no vía timeout si `data-export-blocked` presente |
| GET form security | **Aceptado** en alcance; advertencia informativa WR-02 |
| Radio cards a11y | **OK** fieldset/legend, label nativo, `:has()` fallback; falta focus en summary (WR-04) |
| Loading state | **OK** `Generando…` + `aria-busy`; mejoras WR-03, IN-02 |

---

_Reviewed: 2026-05-29T14:00:00Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_
