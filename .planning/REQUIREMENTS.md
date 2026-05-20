# Requirements: Flask Blog CMS

**Defined:** 2026-05-20
**Core Value:** Código que inspire confianza — type-safe, predecible, fácil de extender

## v1 Requirements

Requirements para este milestone. Cada uno mapea a fases del roadmap.

### Type Safety

- [ ] **TYPE-01**: Models usan SQLAlchemy 2.0 `Mapped[type]` annotations
- [ ] **TYPE-02**: Utilities functions tienen type hints completos (params + return)
- [ ] **TYPE-03**: View handlers tipados con `ResponseReturnValue`
- [ ] **TYPE-04**: Pyright/mypy configurado con `--strict --warn-return-any`
- [ ] **TYPE-05**: CI valida type checking (no warnings permitidas)

### Featured Images

- [ ] **IMG-01**: Sistema extrae primera imagen del contenido Markdown automáticamente
- [ ] **IMG-02**: Listado de blog muestra imagen destacada a la izquierda (si existe)
- [ ] **IMG-03**: Layout: imagen izquierda (40%), título y resumen derecha (60%)
- [ ] **IMG-04**: Imágenes optimizadas <200KB con lazy loading
- [ ] **IMG-05**: Fallback visual apropiado cuando post no tiene imágenes

### Contact Form

- [ ] **CONT-01**: Formulario de contacto con 3-4 campos (nombre, email, mensaje, [asunto opcional])
- [ ] **CONT-02**: Validación de email format en cliente y servidor
- [ ] **CONT-03**: CSRF protection activa (Flask-WTF)
- [ ] **CONT-04**: Protección anti-spam con honeypot + rate limiting (sin CAPTCHA)
- [ ] **CONT-05**: Botón de contacto visible en navegación principal
- [ ] **CONT-06**: Confirmación visual después de envío exitoso

### Email System

- [ ] **EMAIL-01**: Gmail App Password configurado en `.env` con documentación clara
- [ ] **EMAIL-02**: Recuperación de contraseña funcional enviando emails
- [ ] **EMAIL-03**: Emails de contacto llegan al admin
- [ ] **EMAIL-04**: Email sending en queue/background (no bloquea requests)
- [ ] **EMAIL-05**: Health check endpoint valida configuración de email
- [ ] **EMAIL-06**: Logging de errores de email (no `except: pass` silencioso)

## v2 Requirements

Deferred a milestone futuro. Tracked pero no en roadmap actual.

### Performance Optimization

- **PERF-01**: WebP auto-generation para todas las imágenes
- **PERF-02**: CDN integration para static assets
- **PERF-03**: Response caching con Redis
- **PERF-04**: Database query optimization

### Advanced Features

- **ADV-01**: Auto-generación de OG images para social sharing
- **ADV-02**: Respuesta automática de email con tiempo estimado
- **ADV-03**: Dashboard de analytics para mensajes de contacto
- **ADV-04**: Multi-language support

### Testing & Quality

- **TEST-01**: Suite completa de unit tests (70%+ coverage)
- **TEST-02**: Integration tests para email flow
- **TEST-03**: E2E tests con Playwright
- **TEST-04**: Performance benchmarks automatizados

### Infrastructure

- **INFRA-01**: Migraciones con Flask-Migrate
- **INFRA-02**: Migración a PostgreSQL
- **INFRA-03**: Structured logging con structlog
- **INFRA-04**: Monitoring con Sentry/DataDog

## Out of Scope

Explícitamente excluido. Documentado para prevenir scope creep.

| Feature | Reason |
|---------|--------|
| CAPTCHA en formularios | Anti-feature — reduce conversión 30-40%, no funciona contra AI spam. Honeypot + rate limiting son superiores. |
| Campo separado para featured image | Complejidad innecesaria — extraer del Markdown es más simple y mantiene single source of truth. |
| Validación en tiempo real con JavaScript complejo | Over-engineering para blog personal — validación server-side con feedback claro es suficiente. |
| OAuth login (Google, GitHub) | No requerido para blog personal — email/password suficiente. Agregar complejidad sin valor. |
| Real-time notifications | Overkill para volumen esperado — email notifications son adecuadas. |
| Mobile app nativa | Web responsive es suficiente — no hay caso de uso que justifique app. |
| Comments system | Delegado a servicios externos (Disqus, Utterances) si se necesita — no core del CMS. |
| Multi-user roles avanzados | Sistema actual admin/user es suficiente — blog personal no requiere roles complejos. |

## Traceability

Cuáles fases cubren cuáles requirements. Actualizado durante creación de roadmap.

| Requirement | Phase | Status |
|-------------|-------|--------|
| TYPE-01 | TBD | Pending |
| TYPE-02 | TBD | Pending |
| TYPE-03 | TBD | Pending |
| TYPE-04 | TBD | Pending |
| TYPE-05 | TBD | Pending |
| IMG-01 | TBD | Pending |
| IMG-02 | TBD | Pending |
| IMG-03 | TBD | Pending |
| IMG-04 | TBD | Pending |
| IMG-05 | TBD | Pending |
| CONT-01 | TBD | Pending |
| CONT-02 | TBD | Pending |
| CONT-03 | TBD | Pending |
| CONT-04 | TBD | Pending |
| CONT-05 | TBD | Pending |
| CONT-06 | TBD | Pending |
| EMAIL-01 | TBD | Pending |
| EMAIL-02 | TBD | Pending |
| EMAIL-03 | TBD | Pending |
| EMAIL-04 | TBD | Pending |
| EMAIL-05 | TBD | Pending |
| EMAIL-06 | TBD | Pending |

**Coverage:**
- v1 requirements: 21 total
- Mapped to phases: 0
- Unmapped: 21 ⚠️

---
*Requirements defined: 2026-05-20*
*Last updated: 2026-05-20 after initial definition*
