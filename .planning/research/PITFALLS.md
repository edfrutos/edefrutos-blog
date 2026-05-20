# Pitfalls Research

**Domain:** Flask Blog CMS - Type Hints, Contact Forms, Email Configuration
**Researched:** 2026-05-20
**Confidence:** HIGH

## Critical Pitfalls

### Pitfall 1: Type Hint Pollution via `Any`

**What goes wrong:**
Usar `Any` casualmente o dejar funciones sin anotar causa que el type checker ignore errores críticos. `Any` se propaga a través del código como un virus.

**How to avoid:**
1. **Nunca** usar `Any` como solución rápida
2. Anotar `__init__` methods con `-> None` explícitamente
3. Usar `--check-untyped-defs` flag desde el principio
4. Para casos genuinamente dinámicos, usar `Union` types específicos

**Phase to address:**
Fase 1 (Type Hints Base) - Establecer policy de "no `Any`" antes de agregar tipos

---

### Pitfall 2: CSRF Protection Missing from Contact Forms

**What goes wrong:**
Implementar formularios de contacto sin CSRF tokens permite que atacantes envíen requests forjadas desde sitios externos.

**How to avoid:**
1. **Instalar Flask-WTF desde el inicio**
2. **Enable CSRF globally:**
   ```python
   from flask_wtf.csrf import CSRFProtect
   csrf = CSRFProtect(app)
   ```
3. **Add tokens a TODOS los forms:**
   ```html
   <form method="POST">
       {{ csrf_token() }}
   </form>
   ```

**Phase to address:**
Fase 2 (Contact Form) - **BLOCKER**: No implementar formulario sin CSRF protection

---

### Pitfall 3: Email Sending Blocks HTTP Requests

**What goes wrong:**
`mail.send()` es síncrono - bloquea el request thread hasta que el SMTP server responde (2-5 segundos).

**How to avoid:**
**NO usar `mail.send()` directamente en routes.** Soluciones:

1. **Redis Queue (RQ)** - Recomendado para producción
2. **Threading** - Para apps pequeñas
3. **Celery** - Si ya tienes background tasks

**Phase to address:**
Fase 3 (Email Config) - Implementar queue ANTES de configurar Gmail

---

### Pitfall 4: Gmail App Passwords Expire or Get Revoked

**What goes wrong:**
Gmail App Passwords pueden expirar sin aviso o ser revocados. Cuando esto ocurre, todos los emails fallan silenciosamente.

**How to avoid:**
1. **NUNCA suprimir exceptions:**
   ```python
   try:
       mail.send(message)
   except SMTPException as e:
       logger.error(f"Email failed: {e}")
   ```

2. **Health check endpoint:**
   ```python
   @app.route('/health/email')
   def email_health():
       try:
           # Send verification email
           return {"status": "ok"}
       except SMTPException as e:
           return {"status": "error"}, 503
   ```

**Phase to address:**
- Fase 3 (Email Config): Eliminar `except: pass`, agregar logging

---

### Pitfall 5: Optional[T] Without None Checks Causes Runtime Crashes

**What goes wrong:**
Código legacy asume que valores nunca son `None` pero pueden serlo. Crash runtime con `AttributeError: 'NoneType'`.

**How to avoid:**
```python
# GOOD - Early return
user = User.query.get(user_id)
if user is None:
    abort(404)
return user.email  # mypy sabe que user no es None
```

**Phase to address:**
Fase 1 (Type Hints Base) - Establecer pattern de None-checking

## Pitfall-to-Phase Mapping

| Pitfall | Prevention Phase | Verification |
|---------|------------------|--------------|
| `Any` Type Pollution | Fase 1 (Type Hints Base) | `mypy --strict` passes |
| Missing CSRF Protection | Fase 2 (Contact Form) - **BLOCKER** | Manual verification |
| Blocking Email Sending | Fase 3 (Email Config) | Response time < 200ms |
| Gmail Password Issues | Fase 3 (Email Config) | Health check returns 200 |
| Optional None Checks | Fase 1 (Type Hints Base) | Zero AttributeError logs |

## Sources

**Type Hints:**
- MyPy Common Issues — https://mypy.readthedocs.io/en/latest/common_issues.html

**Security:**
- Flask Security Documentation — https://flask.palletsprojects.com/en/stable/web-security/
- CSRF Protection (Flask-WTF) — https://flask-wtf.readthedocs.io/en/latest/csrf/

**Email:**
- Gmail App Password Issues — Stack Overflow verified patterns

---
*Pitfalls research for: Flask Blog CMS*
*Researched: 2026-05-20*
*Confidence: HIGH*
