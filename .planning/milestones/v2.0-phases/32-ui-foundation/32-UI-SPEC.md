---
phase: 32
slug: ui-foundation
status: approved
shadcn_initialized: false
preset: none
created: 2026-05-21
reviewed_at: 2026-05-21
---

# Phase 32 — UI Design Contract

> Contrato visual e interacción para primitivas admin/auth reutilizables. Fuente: CONTEXT.md + DESIGN.md + `app.css` existente.

---

## Design System

| Property | Value |
|----------|-------|
| Tool | none (Flask/Jinja + CSS custom) |
| Preset | not applicable |
| Component library | Custom classes in `static/css/app.css` |
| Icon library | none — texto solo (D-11) |
| Font | `-apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif` |

**Registro visual:** product (admin/auth). Referencia: `PRODUCT.md` §Register override.

---

## Spacing Scale

Valores en `:root` (nuevos tokens, mapeo desde DESIGN.md spacing):

| Token | Value | CSS var | Usage |
|-------|-------|---------|-------|
| xs | 4px | `--space-xs` | Gaps inline, badge padding vertical |
| sm | 8px | `--space-sm` | Compact gaps, checkbox row, util `.gap-2` |
| md | 16px | `--space-md` | Form groups, card padding compact, section gaps |
| lg | 24px | `--space-lg` | Page header margin-bottom, auth panel vertical rhythm |
| xl | 32px | `--space-xl` | Auth card internal padding top/bottom |
| 2xl | 48px | `--space-2xl` | Auth panel outer margin-top |
| 3xl | 64px | `--space-3xl` | Reservado; no usar en fase 32 salvo empty-state vertical |

**Radius tokens:**

| Token | Value | CSS var | Usage |
|-------|-------|---------|-------|
| sm | 4px | `--radius-sm` | Inputs focus offset, small chips |
| md | 8px | `--radius-md` | Buttons, inputs, flash |
| lg | 12px | `--radius-lg` | Cards, auth panel, empty-state icon box |

**Exceptions (justified):**

| Value | Reason |
|-------|--------|
| 44px min-height | WCAG 2.2 target size — buttons, nav links, password toggle (existente) |
| 420px / 520px max-width | Auth panel breakpoints (D-15), no spacing grid |

---

## Typography

Escala restringida — **2 weights:** 400 (regular), 600 (semibold).

| Role | Size | Weight | Line Height | CSS hook |
|------|------|--------|-------------|----------|
| Label | 14px (0.875em) | 600 | 1.4 | `.auth-panel__lead`, form labels |
| Body | 16px (1em) | 400 | 1.7 | `.card`, inputs, empty-state body |
| Heading | 20px (1.25em) | 600 | 1.35 | `.admin-page-header__title`, `.auth-panel__title` |
| Display | 28px (1.75em) | 600 | 1.3 | Reservado fases admin dashboard; no usar en fase 32 |

**Auth pilot (`login.html`):** heading usa role Heading (20px/600), no Display.

---

## Color

| Role | Value | Usage |
|------|-------|-------|
| Dominant (60%) | `#f6f7f9` (`--light`) | Page background, empty-state icon box fill |
| Secondary (30%) | `#fafbfc` (`--surface`), `#1a2332` (`--nav-bg`) | Cards, inputs; nav bar |
| Accent (10%) | `#2f4f6f` (`--primary`) | Ver lista reservada abajo |
| Destructive | `#b42318` (`--error`) | No aplica fase 32; reservado fases users/delete |

**Accent reserved for (exhaustive):**

- Primary button background (`.btn-primary`)
- Text links en formularios auth (`.auth-panel__link`)
- Focus ring en inputs y botones (`--primary-focus`, outline 2px)
- Outline button border/text (`.btn-outline`)
- Paginación activa (existente, no tocar)
- **Not** accent: card backgrounds, table rows, page headers, badges semánticos

**Semantic states (badges/flash — existentes, no redefinir):** success `#0d7a5c`, warning `#b45309`, error `#b42318`, info `#1d4ed8` con pares bg/border/text en `:root`.

---

## Visual Hierarchy

### Auth pilot (`login.html`)

1. **Focal point:** `.auth-panel` card centrada — título + CTA "Entrar"
2. **Secondary:** campos usuario/contraseña
3. **Tertiary:** links "¿Olvidaste…?" / "Solicitar acceso"

### Macro `page_header` (consumo fase 35+)

1. **Focal point:** título izquierda (`.admin-page-header__title`)
2. **Secondary:** subtítulo stats (`.admin-page-header__subtitle`, muted)
3. **Tertiary:** grupo acciones derecha (`.admin-page-header__actions`)

### Macro `empty_state`

1. **Focal point:** heading (required param)
2. **Secondary:** body copy (required param)
3. **Optional:** `.empty-state__icon` caja CSS — no emoji

**No icon-only actions** en fase 32. Password toggle mantiene texto "Mostrar"/"Ocultar".

---

## Component Inventory (new in Phase 32)

Sección CSS: `/* Admin & Auth */` al final de `app.css`.

### Layout

| Class | Purpose |
|-------|---------|
| `.auth-panel` | Contenedor centrado; max-width 420px default, 520px `@media (min-width: 640px)` |
| `.auth-panel__title` | H1 centrado, role Heading |
| `.auth-panel__lead` | Subtítulo centrado, muted, role Label |
| `.auth-panel__link` | Links inline en auth footer/forgot |
| `.auth-panel__row` | Flex row remember/forgot (reemplaza inline flex) |
| `.auth-panel__remember` | Label checkbox inline |
| `.auth-panel__submit` | Full-width primary button wrapper |
| `.admin-page-header` | Flex justify-between, margin-bottom `--space-lg` |
| `.admin-page-header__title` | Page title admin |
| `.admin-page-header__subtitle` | Stats line, `.text-muted`, 14px |
| `.admin-page-header__actions` | Flex gap `--space-sm`, wrap |

### Card modifiers

| Class | Purpose |
|-------|---------|
| `.card--compact` | padding `--space-md` (16px) |
| `.card--flush` | padding 0; overflow hidden; para tablas |

### Tables (admin prep, fase 35+)

| Class | Purpose |
|-------|---------|
| `.admin-table` | width 100%; font-size 14px |
| `.admin-table th` | padding 12px 16px; text-align left; border-bottom 1px `--border` |
| `.admin-table td` | padding 10px 16px; vertical-align middle |

### Macros (`templates/macros/ui.html`)

**`page_header(title, subtitle=None, caller=None)`**

```jinja
{% macro page_header(title, subtitle=None) %}
<div class="admin-page-header">
  <div>
    <h1 class="admin-page-header__title">{{ title }}</h1>
    {% if subtitle %}<p class="admin-page-header__subtitle">{{ subtitle }}</p>{% endif %}
  </div>
  {% if caller %}<div class="admin-page-header__actions">{{ caller() }}</div>{% endif %}
</div>
{% endmacro %}
```

Usage: `{% call page_header('Usuarios', '12 activos') %}...buttons...{% endcall %}`

**`empty_state(heading, body, show_icon=True)`**

```jinja
{% macro empty_state(heading, body, show_icon=True) %}
<div class="empty-state">
  {% if show_icon %}<div class="empty-state__icon" aria-hidden="true">—</div>{% endif %}
  <h2 class="empty-state__heading">{{ heading }}</h2>
  <p class="empty-state__body">{{ body }}</p>
</div>
{% endmacro %}
```

Add `.empty-state__heading` (20px/600) and `.empty-state__body` (16px/400, muted) if not present.

---

## Copywriting Contract

| Element | Copy | Notes |
|---------|------|-------|
| Login primary CTA | **Entrar** | Pilot `login.html`; verbo específico |
| Login heading | **Iniciar sesión** | Mantener copy actual |
| Login lead | **Accede con tu usuario o email** | Mantener |
| Login forgot link | **¿Olvidaste tu contraseña?** | Mantener |
| Login register link | **Solicitar acceso** | Mantener |
| Password toggle | **Mostrar** / **Ocultar** | Mantener; no icon-only |
| Empty state (example dashboard) | Heading: **Aún no hay posts** · Body: **Crea tu primera entrada con el botón «Nuevo post».** | Ejemplo para macro; caller supplies text |
| Empty state (example users) | Heading: **No hay usuarios pendientes** · Body: **Las solicitudes de registro aparecerán aquí.** | Ejemplo documentación macro |
| Error state (foundation) | No aplica — flash messages existentes en `base.html` | Fase 33+ auth errors |

**Destructive actions:** ninguna en fase 32.

**Prohibido:** emojis en UI, CTAs genéricos ("Submit", "OK", "Guardar" sin contexto en nuevos componentes — reutilizar copy existente en pilot).

---

## Pilot Migration (`login.html`)

| Inline style | Replacement class |
|--------------|-------------------|
| `max-width:420px;margin:60px auto` | `.auth-panel` wrapper |
| h1 inline styles | `.auth-panel__title` |
| p lead inline | `.auth-panel__lead` |
| form-group flex row | `.auth-panel__row`, `.auth-panel__remember` |
| forgot link inline | `.auth-panel__link` |
| submit button inline | `.auth-panel__submit` + `.btn.btn-primary` width 100% via class |
| footer link inline | `.auth-panel__link` |

**No usar macro `page_header` en login** — auth usa `.auth-panel__title` directo (D-10 discretion).

---

## Registry Safety

| Registry | Blocks Used | Safety Gate |
|----------|-------------|-------------|
| shadcn official | none | not applicable |
| Third-party | none | not applicable |

Proyecto Flask/Jinja — sin `components.json`. Manual design system declarado arriba.

---

## Checker Sign-Off

- [x] Dimension 1 Copywriting: PASS
- [x] Dimension 2 Visuals: PASS
- [x] Dimension 3 Color: PASS
- [x] Dimension 4 Typography: PASS
- [x] Dimension 5 Spacing: PASS
- [x] Dimension 6 Registry Safety: PASS

**Approval:** approved 2026-05-21

---

## Compliance Notes (CONTEXT.md)

| Decision | UI-SPEC alignment |
|----------|-------------------|
| D-01 monolito app.css | ✓ Single file, `/* Admin & Auth */` section |
| D-02 prefix naming | ✓ `.admin-*`, `.auth-*` |
| D-11 texto solo | ✓ No icons |
| D-13 compact admin | ✓ `.card--compact`, table padding 10–12px |
| D-14 card modifiers | ✓ `--compact`, `--flush` |
| D-15 auth responsive | ✓ 420/520px breakpoints |

---

*Phase: 32-ui-foundation*
*Generated: 2026-05-21*
