---
phase: 33
slug: auth-templates
status: approved
shadcn_initialized: false
preset: none
created: 2026-05-21
reviewed_at: 2026-05-21
---

# Phase 33 — UI Design Contract

> Contrato visual e interacción para pantallas auth. Extiende fase 32 (UI-SPEC 32). Fuente: 33-CONTEXT.md.

---

## Design System

```sh
| Property | Value |
|----------|-------|
| Tool | none (hereda fase 32) |
| Component library | `.auth-panel*` + `.password-field` en `app.css` |
| Icon library | none — texto solo |
| Font | System stack (hereda DESIGN.md) |
```

**Registro:** product. **Pantallas:** login (re-touch), register, forgot_password, reset_password, pending.

---

## Spacing Scale

Hereda tokens fase 32 (`--space-*`, `--radius-*`). Sin nuevos tokens salvo uso de existentes.

```sh

| Token | Usage fase 33 |
|-------|----------------|
| `--space-md` (16px) | Gap en `.auth-panel__grid` |
| `--space-xl` (32px) | Padding vertical pending card (opcional vía card default) |
| `--space-lg` (24px) | Margin bajo lead copy |
```

**New class spacing:**

```sh
| Class | Rule |
|-------|------|
| `.auth-panel__grid` | `gap: var(--space-md)`; 2 cols ≥640px, 1 col `<640px` |

**Exceptions:** 44px min-height en `.password-toggle`, `.btn` (existente).

---

## Typography

Hereda escala fase 32 (14/16/20px, weights 400/600).

| Screen | Title role | Lead role |
|--------|------------|-----------|
| login | `.auth-panel__title` — Iniciar sesión | `.auth-panel__lead` |
| register | `.auth-panel__title` — Crear cuenta | `.auth-panel__lead` |
| forgot | `.auth-panel__title` — Recuperar contraseña | `.auth-panel__lead` |
| reset | `.auth-panel__title` — Nueva contraseña | `.auth-panel__lead` |
| pending | `.auth-panel__title` — Solicitud enviada | body copy 16px/400 |

---
```

## Color

Hereda 60/30/10 fase 32. Sin cambios de paleta.

**Accent reserved for:** primary buttons, `.auth-panel__link`, focus rings, outline buttons — igual que fase 32.

**Pending page:** fondo card `--surface`, texto body `--text-muted`; sin acento en fondos de sección.

---

## Visual Hierarchy

Patrón único auth: `.auth-panel` > `.card` > (title → lead → form/status → footer link).

| Screen | Focal point | Secondary | Tertiary |
|--------|-------------|-----------|----------|
| login | CTA **Entrar** | campos credenciales | links forgot/register |
| register | CTA **Solicitar acceso** | grid nombre/apellidos | link Inicia sesión |
| forgot | CTA **Enviar enlace de recuperación** | campo email | Volver al login |
| reset | CTA **Guardar nueva contraseña** | campos password | — |
| pending | mensaje aprobación pendiente | CTA **Volver al blog** | — |

**Pending:** optional `.empty-state__icon` (caja CSS con guión) above title — no emoji ⏳.

---

## Component Inventory (Phase 33)

### New CSS (append to `/* Admin & Auth */`)

```css
.auth-panel__grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: var(--space-md);
}

@media (max-width: 639px) {
    .auth-panel__grid {
        grid-template-columns: 1fr;
    }
}

.auth-panel__hint {
    font-size: 0.875em;
    font-weight: 400;
    color: var(--text-muted);
}

.auth-panel__status-body {
    color: var(--text-muted);
    line-height: 1.7;
    margin-bottom: var(--space-lg);
    text-align: center;
}
```

### Password field (existing — reuse)

All password inputs wrapped in `.password-field` > `input` + `button.password-toggle`.

Toggle button spec:

- Initial text: **Mostrar**
- Toggled text: **Ocultar**
- Attributes: `type="button"`, `aria-controls="{inputId}"`, `aria-pressed="true|false"`
- **Prohibido:** 👁, 🙈, icon-only

### Template structure per screen

**login.html** (re-touch only — structure exists):

- Add `autocomplete="username"` on username field
- Add `autocomplete="current-password"` on password
- Verify `aria-pressed` on toggle

**register.html:**

- `.auth-panel` > `.card`
- `.auth-panel__grid` for first_name / last_name
- `.auth-panel__submit` wraps submit button
- Footer: `.auth-panel__link`

**forgot_password.html:**

- Same shell as login (420px default)
- Single email field; `.auth-panel__submit`

**reset_password.html:**

- Two `.password-field` blocks
- Toggle JS must set `aria-pressed` and text Mostrar/Ocultar (replace emoji toggle)

**pending.html:**

- `.auth-panel` > `.card.text-center`
- Optional `.empty-state__icon` (aria-hidden)
- `.auth-panel__title`, `.auth-panel__status-body`
- `<a class="btn btn-outline">Volver al blog</a>`

---

## Copywriting Contract

| Screen | Element | Copy |
|--------|---------|------|
| login | CTA | **Entrar** |
| login | lead | Accede con tu usuario o email |
| register | title | **Crear cuenta** |
| register | lead | Tu cuenta quedará pendiente de aprobación por un administrador. |
| register | CTA | **Solicitar acceso** |
| register | footer | ¿Ya tienes cuenta? **Inicia sesión** |
| forgot | title | **Recuperar contraseña** |
| forgot | lead | Introduce tu email y te enviaremos un enlace para restablecer tu contraseña. |
| forgot | CTA | **Enviar enlace de recuperación** |
| forgot | back link | **Volver al login** (sin ←) |
| reset | title | **Nueva contraseña** |
| reset | lead | Elige una contraseña segura de al menos 8 caracteres. |
| reset | CTA | **Guardar nueva contraseña** |
| pending | title | **Solicitud enviada** |
| pending | body | Tu cuenta está **pendiente de aprobación** por un administrador. Recibirás un email en cuanto sea revisada. |
| pending | CTA | **Volver al blog** |
| password toggle | all | **Mostrar** / **Ocultar** |

**Prohibido:** Submit, OK, Guardar (solo), emojis en UI.

---

## Accessibility Contract (WCAG 2.2 AA)

### Autocomplete map

| Field | autocomplete |
|-------|--------------|
| login username | `username` |
| login password | `current-password` |
| register username | `username` |
| register email | `email` |
| register first/last name | `given-name` / `family-name` |
| register password | `new-password` |
| register password2 | `new-password` |
| forgot email | `email` |
| reset password fields | `new-password` |

### ARIA patterns

| Pattern | Requirement |
|---------|-------------|
| Labels | Every input has `<label for="id">` |
| Required | `required` attribute + visible label (asterisk or " *" where existing) |
| Password hint (register) | `<span id="pwd-hint" class="auth-panel__hint">` + `aria-describedby="pwd-hint"` on password input |
| Password toggle | `aria-controls`, `aria-pressed`, visible text label |
| Pending icon box | `aria-hidden="true"` on decorative `.empty-state__icon` |
| Focus | All interactive elements use `:focus-visible` from app.css |

### Error states

Server validation errors via flash messages in `base.html` — no inline field errors (backend unchanged). Flash region already live in layout.

---

## Screen Migration Checklist

| Template | Remove `style=` | Remove emoji | auth-panel classes | password-field | a11y pass |
|----------|-----------------|--------------|-------------------|----------------|-----------|
| login.html | ✓ (done) | ✓ | ✓ | ✓ | re-touch |
| register.html | required | 👁×2 | required | required | required |
| forgot_password.html | required | — | required | n/a | required |
| reset_password.html | required | 👁/🙈 | required | required | required |
| pending.html | required | ⏳ | required | n/a | required |

---

## Registry Safety

| Registry | Blocks | Safety Gate |
|----------|--------|-------------|
| none | — | not applicable |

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

## Compliance (33-CONTEXT.md)

| Decision | UI-SPEC |
|----------|---------|
| D-01 toggle texto | ✓ Mostrar/Ocultar |
| D-05 auth-panel__grid | ✓ CSS spec |
| D-07 pending sin emoji | ✓ |
| D-09 Volver al blog | ✓ sin flecha |
| D-10–14 WCAG full | ✓ autocomplete + aria table |
| D-15 profile excluded | ✓ not in checklist |

---

*Phase: 33-auth-templates*
*Generated: 2026-05-21*
