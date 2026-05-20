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

- [x] **IMG-01**: Sistema extrae primera imagen del contenido Markdown automáticamente
- [x] **IMG-02**: Listado de blog muestra imagen destacada a la izquierda (si existe)
- [x] **IMG-03**: Layout: imagen izquierda (40%), título y resumen derecha (60%)
- [x] **IMG-04**: Imágenes optimizadas <200KB con lazy loading
- [x] **IMG-05**: Fallback visual apropiado cuando post no tiene imágenes

### Contact Form

- [x] **CONT-01**: Formulario de contacto con 3-4 campos (nombre, email, mensaje, [asunto opcional])
- [x] **CONT-02**: Validación de email format en cliente y servidor
- [x] **CONT-03**: CSRF protection activa (Flask-WTF)
- [x] **CONT-04**: Protección anti-spam con honeypot + rate limiting (sin CAPTCHA)
- [x] **CONT-05**: Botón de contacto visible en navegación principal
- [x] **CONT-06**: Confirmación visual después de envío exitoso

### Email System

- [x] **EMAIL-01**: Gmail App Password configurado en `.env` con documentación clara
- [x] **EMAIL-02**: Recuperación de contraseña funcional enviando emails
- [x] **EMAIL-03**: Emails de contacto llegan al admin
- [x] **EMAIL-04**: Email sending en queue/background (no bloquea requests)
- [x] **EMAIL-05**: Health check endpoint valida configuración de email
- [x] **EMAIL-06**: Logging de errores de email (no `except: pass` silencioso)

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
| TYPE-01 | Phase 1 | Pending |
| TYPE-02 | Phase 1 | Pending |
| TYPE-03 | Phase 1 | Pending |
| TYPE-04 | Phase 1 | Pending |
| TYPE-05 | Phase 1 | Pending |
| IMG-01 | Phase 2 | Complete |
| IMG-02 | Phase 2 | Complete |
| IMG-03 | Phase 2 | Complete |
| IMG-04 | Phase 2 | Complete |
| IMG-05 | Phase 2 | Complete |
| CONT-01 | Phase 2 | Complete |
| CONT-02 | Phase 2 | Complete |
| CONT-03 | Phase 2 | Complete |
| CONT-04 | Phase 2 | Complete |
| CONT-05 | Phase 2 | Complete |
| CONT-06 | Phase 2 | Complete |
| EMAIL-01 | Phase 3 | Complete |
| EMAIL-02 | Phase 3 | Complete |
| EMAIL-03 | Phase 3 | Complete |
| EMAIL-04 | Phase 3 | Complete |
| EMAIL-05 | Phase 3 | Complete |
| EMAIL-06 | Phase 3 | Complete |

**Coverage:**
- v1 requirements: 21 total
- Mapped to phases: 21
- Unmapped: 0 ✓

---
*Requirements defined: 2026-05-20*
*Last updated: 2026-05-20 after initial definition*
