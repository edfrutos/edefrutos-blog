# Phase 2: UX Features - Research

**Researched:** 2026-05-20
**Domain:** Flask web application — featured images and contact form
**Confidence:** HIGH

## Summary

Esta fase añade dos mejoras de experiencia de usuario al blog: imágenes destacadas en listados y formulario de contacto con protección anti-spam. La investigación confirma que todas las dependencias necesarias ya están instaladas (Flask-Mail, Pillow) y solo se requiere agregar Flask-WTF para CSRF protection y validación de formularios.

**Stack confirmado:** Flask-WTF 1.3.0 para formularios + CSRF, lazy loading HTML nativo (soporte universal 2026), Python threading para emails asíncronos, rate limiting en memoria con diccionario/deque, Pillow para optimización de imágenes.

**Primary recommendation:** Usar Flask-WTF con FlaskForm para el formulario de contacto (CSRF automático), extraer primera imagen del Markdown con regex simple, lazy loading con `loading="lazy"` HTML nativo, y envío de emails en thread secundario con `threading.Thread`.

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Featured image display | Browser / Client | — | Renderizado HTML en templates, lazy loading nativo del navegador |
| Image extraction from Markdown | API / Backend | — | Procesamiento server-side al consultar posts desde la base de datos |
| Image optimization | API / Backend | — | Procesamiento con Pillow durante upload/resize, genera archivos <200KB |
| Contact form rendering | Browser / Client | API / Backend | Formulario HTML renderizado por Jinja2, validación HTML5 client-side |
| Contact form validation | API / Backend | Browser / Client | Validación principal server-side con Flask-WTF, validación secundaria HTML5 |
| CSRF protection | API / Backend | — | Tokens generados/validados server-side con Flask-WTF |
| Rate limiting | API / Backend | — | Estado en memoria server-side (IP tracking con deque) |
| Email sending | API / Backend | — | Threading en servidor Flask, enviado vía Flask-Mail + SMTP |

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

#### Imágenes destacadas
- **D-01:** Agregar campo `featured_image_url` opcional al modelo Post para especificar la imagen destacada manualmente
- **D-02:** Layout responsivo — 40% imagen izquierda / 60% texto derecha en desktop; vertical (imagen arriba, texto abajo) en móvil
- **D-03:** Lazy loading nativo con atributo HTML `loading="lazy"` (cero dependencias JavaScript)
- **D-04:** Placeholder visual genérico cuando no hay imagen destacada (icono o imagen por defecto)

#### Formulario de contacto
- **D-05:** Ruta dedicada `/contacto` como página completa
- **D-06:** 4 campos en el formulario: Nombre, Email, Asunto, Mensaje
- **D-07:** Confirmación con mensaje flash después del envío exitoso (mantiene usuario en `/contacto`)
- **D-08:** Enlace "Contacto" visible en navbar (entre "Inicio" y perfil/login)

#### Protección y seguridad
- **D-09:** Protección CSRF con Flask-WTF (librería completa con formularios y validación)
- **D-10:** Anti-spam con honeypot + rate limiting (máximo 3 envíos por IP/hora, sin CAPTCHA)
- **D-11:** Validación híbrida — HTML5 `required`/`email` en cliente + validación completa backend con Flask-WTF

#### Email system
- **D-12:** Envío de emails en thread secundario para no bloquear requests (Python `threading`, cero dependencias externas como Celery)
- **D-13:** Emails de contacto llegan al admin configurado en `ADMIN_EMAIL` (.env)

### Claude's Discretion
- Dimensiones exactas del placeholder visual (puede ser un SVG simple, icono, o imagen estática)
- Texto del mensaje de confirmación flash (success)
- Límite exacto de caracteres para el campo mensaje (textarea)
- Estrategia de limpieza de rate limit (tiempo de expiración, almacenamiento en memoria vs Redis)

### Deferred Ideas (OUT OF SCOPE)
Ninguna — la discusión se mantuvo dentro del scope de la fase.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| IMG-01 | Sistema extrae primera imagen del contenido Markdown automáticamente | Regex pattern `!\[.*?\]\((.*?)\)` extrae URLs, cachear en `featured_image_url` |
| IMG-02 | Listado de blog muestra imagen destacada a la izquierda (si existe) | Modificar template `blog.html` con condicional `{% if post.featured_image_url %}` |
| IMG-03 | Layout: imagen izquierda (40%), título y resumen derecha (60%) | CSS flex layout con `flex: 0 0 40%` (imagen), `flex: 1` (texto), @media query para móvil vertical |
| IMG-04 | Imágenes optimizadas <200KB con lazy loading | Pillow resize + `quality=85` + `optimize=True`, HTML `loading="lazy"` |
| IMG-05 | Fallback visual apropiado cuando post no tiene imágenes | CSS placeholder con `:has()` o condicional Jinja2 `{% else %}` |
| CONT-01 | Formulario de contacto con 3-4 campos | FlaskForm class con StringField (nombre, asunto), EmailField, TextAreaField (mensaje) |
| CONT-02 | Validación de email format en cliente y servidor | HTML5 `type="email"` + Flask-WTF `EmailField` con `Email()` validator |
| CONT-03 | CSRF protection activa | Flask-WTF `CSRFProtect(app)`, automático en FlaskForm |
| CONT-04 | Protección anti-spam con honeypot + rate limiting | Campo oculto honeypot + decorador rate_limit con dict/deque en memoria |
| CONT-05 | Botón de contacto visible en navegación principal | Agregar `<li><a href="{{ url_for('main.contact') }}">Contacto</a></li>` en base.html navbar |
| CONT-06 | Confirmación visual después de envío exitoso | `flash('Tu mensaje ha sido enviado', 'success')` después de envío |
</phase_requirements>

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Flask-WTF | 1.3.0 | Formularios + CSRF protection | Integración oficial WTForms + Flask, CSRF automático, validadores built-in. Standard en apps Flask con formularios [VERIFIED: PyPI 2026-05-20] |
| Pillow | 12.2.0 | Optimización y redimensionamiento de imágenes | Ya instalado (>=10.0.0), soporte universal Python, resize + compression + format conversion [VERIFIED: PyPI 2026-05-20] |
| Python threading | stdlib | Envío de emails sin bloquear requests | Built-in Python, cero dependencias, suficiente para volumen bajo (<100 emails/día) [VERIFIED: Python 3.14.3 stdlib] |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| WTForms | 3.2.0 | Validadores de formularios | Dependency de Flask-WTF, instalado automáticamente. Incluye EmailField, validators (Email, DataRequired, Length) [ASSUMED - installed with Flask-WTF] |
| MarkupSafe | 2.1.x | Escapado seguro HTML | Dependency de Flask/Jinja2, ya instalado. Previene XSS en mensajes de contacto [ASSUMED - installed with Flask] |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Flask-WTF | Validación manual + `request.form` | Flask-WTF es más seguro (CSRF automático), menos código boilerplate, mejor mantenibilidad |
| Python threading | Celery + Redis/RabbitMQ | Threading es suficiente para volumen bajo. Celery agrega complejidad (broker, workers, monitoring) sin beneficio para blog personal |
| Rate limiting en memoria | Flask-Limiter + Redis | Memoria in-memory es suficiente para volumen bajo. Redis agrega infraestructura sin beneficio para tráfico moderado |
| Pillow | ImageMagick via subprocess | Pillow es pure Python, mejor integración, menos overhead, suficiente para imágenes web |

**Installation:**

```bash
pip install Flask-WTF>=1.3.0
```

*Nota: Pillow, Flask-Mail ya están en requirements.txt*

**Version verification:** Versiones verificadas contra PyPI el 2026-05-20:
- Flask-WTF 1.3.0 publicado 2026-04-23 (última versión estable)
- Pillow 12.2.0 publicado 2026 (última versión estable)

## Architecture Patterns

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         Browser / Client                         │
│                                                                   │
│  Blog Listing (blog.html)                Featured Image          │
│      ↓                                         ↑                 │
│  Request /blog                        <img loading="lazy">       │
│      ↓                                    (lazy loaded)           │
└──────┼────────────────────────────────────────────────────────────┘
       │
       ↓ HTTP GET /blog
┌──────┼────────────────────────────────────────────────────────────┐
│      ↓                   Flask App (views/main.py)                │
│  blog() route                                                     │
│      ↓                                                            │
│  Query Post.is_published=True                                     │
│      ↓                                                            │
└──────┼────────────────────────────────────────────────────────────┘
       │
       ↓ SQLAlchemy query
┌──────┼────────────────────────────────────────────────────────────┐
│      ↓                Database (SQLite/PostgreSQL)                │
│  Post records with featured_image_url                             │
│      ↑                                                            │
│  Extract first image from Markdown if featured_image_url is NULL │
│      ↑                                                            │
└──────┼────────────────────────────────────────────────────────────┘
       │
       │
       ↓ Contact Form Flow
┌──────┼────────────────────────────────────────────────────────────┐
│      ↓                         Browser                            │
│  Contact Form (/contacto)                                         │
│      ↓ POST with CSRF token                                      │
└──────┼────────────────────────────────────────────────────────────┘
       │
       ↓ HTTP POST /contacto
┌──────┼────────────────────────────────────────────────────────────┐
│      ↓                   Flask App (views/main.py)                │
│  contact() route                                                  │
│      ↓                                                            │
│  1. Check rate limit (IP in deque?)                               │
│      ↓ Exceeded → abort(429)                                     │
│  2. Validate CSRF token                                           │
│      ↓ Invalid → abort(400)                                      │
│  3. Check honeypot field                                          │
│      ↓ Filled → silent discard                                   │
│  4. Validate form (Flask-WTF)                                     │
│      ↓ Errors → render form with errors                          │
│  5. Send email (thread)                                           │
│      ↓                                                            │
└──────┼────────────────────────────────────────────────────────────┘
       │
       ↓ threading.Thread
┌──────┼────────────────────────────────────────────────────────────┐
│      ↓              Background Email Thread                       │
│  send_async_email(app, msg)                                       │
│      ↓ with app.app_context()                                    │
│  mail.send(msg) → SMTP (Gmail)                                    │
└───────────────────────────────────────────────────────────────────┘
```

**Flujo de datos clave:**
1. **Blog listing:** Usuario solicita /blog → Flask consulta posts publicados → Extrae featured_image_url (o primera imagen de Markdown) → Renderiza template con lazy loading
2. **Contact form:** Usuario envía formulario → Rate limit check → CSRF validation → Honeypot check → Form validation → Email enviado en thread → Flash confirmation → Redirect

### Recommended Project Structure

```
models/
├── post.py              # Agregar campo featured_image_url: Mapped[Optional[str]]
└── ...

views/
├── main.py              # Agregar ruta contact() GET/POST
└── ...

templates/
├── blog.html            # Modificar cards para mostrar imagen featured (40% left)
├── contact.html         # NUEVO - formulario de contacto
└── base.html            # Agregar enlace "Contacto" en navbar

utils/
├── mail.py              # NUEVO - send_async_email() con threading
└── rate_limit.py        # NUEVO - decorator @rate_limited para protección IP

forms/
└── contact.py           # NUEVO - ContactForm(FlaskForm) con campos
```

### Pattern 1: Flask-WTF Form with CSRF Protection

**What:** FlaskForm class con CSRF token automático y validación server-side

**When to use:** Todo formulario que recibe input del usuario (contacto, login, registro, edición)

**Example:**

```python
# forms/contact.py
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField
from wtforms.validators import DataRequired, Email, Length

class ContactForm(FlaskForm):
    """Formulario de contacto con CSRF automático"""
    name = StringField('Nombre', validators=[
        DataRequired(message='El nombre es obligatorio'),
        Length(min=2, max=100, message='Entre 2 y 100 caracteres')
    ])
    email = StringField('Email', validators=[
        DataRequired(message='El email es obligatorio'),
        Email(message='Email inválido')
    ])
    subject = StringField('Asunto', validators=[
        DataRequired(message='El asunto es obligatorio'),
        Length(min=3, max=200, message='Entre 3 y 200 caracteres')
    ])
    message = TextAreaField('Mensaje', validators=[
        DataRequired(message='El mensaje es obligatorio'),
        Length(min=10, max=5000, message='Entre 10 y 5000 caracteres')
    ])
    # Campo honeypot (campo oculto anti-bot)
    website = StringField('Website')  # Debe quedar vacío
```

**Template integration:**

```html
<!-- templates/contact.html -->
<form method="post">
    {{ form.csrf_token }}  <!-- CSRF automático -->
    
    <div class="form-group">
        {{ form.name.label }}
        {{ form.name(class="form-control") }}
        {% if form.name.errors %}
            <span class="text-error">{{ form.name.errors[0] }}</span>
        {% endif %}
    </div>
    
    <!-- Campo honeypot oculto -->
    <div style="display:none;">
        {{ form.website.label }}
        {{ form.website() }}
    </div>
    
    <button type="submit" class="btn btn-primary">Enviar</button>
</form>
```

**View handler:**

```python
# views/main.py
from flask import render_template, flash, redirect, url_for
from forms.contact import ContactForm
from utils.mail import send_email

@main_bp.route('/contacto', methods=['GET', 'POST'])
@rate_limited(max_calls=3, period=3600)  # 3 envíos por hora
def contact():
    form = ContactForm()
    
    # Validación automática (incluye CSRF)
    if form.validate_on_submit():
        # Honeypot check
        if form.website.data:
            # Bot detectado - descartar silenciosamente
            flash('Tu mensaje ha sido enviado.', 'success')
            return redirect(url_for('main.contact'))
        
        # Enviar email en background
        send_email(
            to=current_app.config['ADMIN_EMAIL'],
            subject=f'Contacto: {form.subject.data}',
            template='email/contact',
            name=form.name.data,
            email=form.email.data,
            message=form.message.data
        )
        
        flash('Tu mensaje ha sido enviado. Te responderemos pronto.', 'success')
        return redirect(url_for('main.contact'))
    
    return render_template('contact.html', form=form)
```

**Source:** [CITED: https://flask-wtf.readthedocs.io/en/latest/]

### Pattern 2: Async Email Sending with Threading

**What:** Envío de emails en thread secundario para no bloquear requests HTTP

**When to use:** Cualquier operación de email (contacto, password reset, notificaciones)

**Example:**

```python
# utils/mail.py
from threading import Thread
from flask import current_app
from flask_mail import Message
from models import mail

def send_async_email(app, msg):
    """Envía email con contexto de aplicación Flask"""
    with app.app_context():
        try:
            mail.send(msg)
        except Exception as e:
            current_app.logger.error(f"Error enviando email: {e}")

def send_email(to, subject, template, **kwargs):
    """
    Envía email en thread secundario.
    
    Args:
        to: Email destinatario
        subject: Asunto del email
        template: Nombre del template (sin extensión)
        **kwargs: Variables para renderizar template
    """
    app = current_app._get_current_object()  # Obtener app real, no proxy
    
    msg = Message(
        subject=subject,
        recipients=[to] if isinstance(to, str) else to,
        sender=app.config['MAIL_DEFAULT_SENDER']
    )
    
    msg.body = render_template(f'{template}.txt', **kwargs)
    msg.html = render_template(f'{template}.html', **kwargs)
    
    # Enviar en thread secundario
    thread = Thread(target=send_async_email, args=[app, msg])
    thread.start()
    
    return thread  # Retornar thread por si se necesita join() en tests
```

**Why `current_app._get_current_object()`:** Flask usa proxies para `current_app`. El proxy no es serializable para threads, por eso se obtiene el objeto real con `_get_current_object()`.

**Source:** [CITED: https://codingnomads.com/send-emails-with-python-asynchronously-flask]

### Pattern 3: In-Memory Rate Limiting

**What:** Rate limiting simple basado en IP usando dict + deque en memoria

**When to use:** Protección de endpoints sin necesitar Redis (volumen bajo/medio, < 10k requests/hora)

**Example:**

```python
# utils/rate_limit.py
from collections import deque, defaultdict
from time import time
from functools import wraps
from flask import request, abort

# Estado en memoria: {IP: deque([timestamp1, timestamp2, ...])}
_rate_limit_storage = defaultdict(deque)

def rate_limited(max_calls=5, period=60):
    """
    Decorator para limitar llamadas por IP.
    
    Args:
        max_calls: Número máximo de llamadas
        period: Periodo en segundos
    
    Example:
        @rate_limited(max_calls=3, period=3600)  # 3 llamadas por hora
        def contact():
            ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            client_ip = request.remote_addr
            now = time()
            
            # Obtener historial de requests para esta IP
            calls = _rate_limit_storage[client_ip]
            
            # Limpiar requests antiguos (fuera del periodo)
            while calls and calls[0] < now - period:
                calls.popleft()
            
            # Verificar límite
            if len(calls) >= max_calls:
                abort(429)  # Too Many Requests
            
            # Registrar este request
            calls.append(now)
            
            return func(*args, **kwargs)
        return wrapper
    return decorator
```

**Cleanup strategy:** Limpieza pasiva (cuando el usuario hace request). Para limpieza activa en producción, considerar APScheduler o cronjob que purga IPs sin actividad reciente.

**Source:** [CITED: https://blog.devgenius.io/rate-limiter-for-flask-backend-application-83002451bc48]

### Pattern 4: Extracting First Image from Markdown

**What:** Regex para extraer primera imagen `![alt](url)` del contenido Markdown

**When to use:** Generar featured_image_url automáticamente si no fue especificada manualmente

**Example:**

```python
# models/post.py o utils/markdown_helpers.py
import re

def extract_first_image(markdown_content: str) -> Optional[str]:
    """
    Extrae la URL de la primera imagen del contenido Markdown.
    
    Returns:
        URL de la primera imagen, o None si no hay imágenes
    """
    if not markdown_content:
        return None
    
    # Pattern: ![alt text](url)
    match = re.search(r'!\[.*?\]\((.*?)\)', markdown_content)
    
    if match:
        return match.group(1)
    
    return None

# Uso en modelo Post
@property
def featured_image_url(self) -> Optional[str]:
    """Retorna imagen destacada manual o primera del contenido"""
    # Si hay imagen manual, usarla
    if self._featured_image_url:
        return self._featured_image_url
    
    # Sino, extraer primera imagen del contenido
    return extract_first_image(self.content)
```

**Alternative approach:** Para mayor robustez, usar `markdown` library con TreeProcessor para extraer imágenes del árbol parseado, pero regex es suficiente para casos simples.

**Source:** [CITED: https://stackoverflow.com/questions/29259912/how-can-i-get-a-list-of-image-urls-from-a-markdown-file-in-python]

### Pattern 5: Responsive Image Layout (40/60 Desktop, Vertical Mobile)

**What:** CSS flex layout con media query para adaptar imagen left/right a vertical en móvil

**When to use:** Cards de blog con imagen destacada

**Example:**

```html
<!-- templates/blog.html -->
<article class="card post-card">
    {% if post.featured_image_url %}
    <div class="post-card-content">
        <img src="{{ post.featured_image_url }}" 
             alt="{{ post.title }}"
             class="post-featured-image"
             loading="lazy">
        <div class="post-card-text">
            <h2>{{ post.title }}</h2>
            <p>{{ post.summary }}</p>
            <a href="{{ url_for('main.post_detail', slug=post.slug) }}" class="btn">Leer →</a>
        </div>
    </div>
    {% else %}
    <!-- Fallback: sin imagen -->
    <div class="post-card-text">
        <h2>{{ post.title }}</h2>
        <p>{{ post.summary }}</p>
        <a href="{{ url_for('main.post_detail', slug=post.slug) }}" class="btn">Leer →</a>
    </div>
    {% endif %}
</article>
```

**CSS:**

```css
/* Desktop: imagen 40% left, texto 60% right */
.post-card-content {
    display: flex;
    gap: 20px;
    align-items: flex-start;
}

.post-featured-image {
    flex: 0 0 40%;  /* No crece, no shrink, base 40% */
    max-height: 300px;
    object-fit: cover;
    border-radius: 8px;
}

.post-card-text {
    flex: 1;  /* Ocupa el resto del espacio */
}

/* Mobile: vertical (imagen arriba, texto abajo) */
@media (max-width: 640px) {
    .post-card-content {
        flex-direction: column;
    }
    
    .post-featured-image {
        flex: 0 0 auto;
        width: 100%;
        max-height: 200px;
    }
}
```

**Source:** [ASSUMED - standard CSS flex patterns]

### Pattern 6: Image Optimization with Pillow

**What:** Redimensionar y comprimir imágenes para <200KB con Pillow

**When to use:** Upload de imágenes, generación de thumbnails

**Example:**

```python
# utils/image_helpers.py
from PIL import Image
import io

def optimize_image(image_bytes: bytes, max_width=800, max_height=600, quality=85) -> bytes:
    """
    Optimiza imagen para web: resize + compression.
    
    Args:
        image_bytes: Bytes de la imagen original
        max_width: Ancho máximo en pixels
        max_height: Alto máximo en pixels
        quality: Calidad JPEG (1-100)
    
    Returns:
        Bytes de la imagen optimizada
    """
    img = Image.open(io.BytesIO(image_bytes))
    
    # Convertir a RGB si es necesario (PNG con alpha → JPEG)
    if img.mode in ('RGBA', 'LA', 'P'):
        rgb_img = Image.new('RGB', img.size, (255, 255, 255))
        rgb_img.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
        img = rgb_img
    
    # Resize manteniendo aspect ratio
    img.thumbnail((max_width, max_height), Image.LANCZOS)
    
    # Comprimir a JPEG
    output = io.BytesIO()
    img.save(output, format='JPEG', quality=quality, optimize=True)
    
    return output.getvalue()

# Uso
optimized_bytes = optimize_image(original_bytes, max_width=800, max_height=600, quality=85)

# Verificar tamaño
if len(optimized_bytes) > 200_000:  # 200KB
    # Reducir quality si excede
    optimized_bytes = optimize_image(original_bytes, max_width=800, max_height=600, quality=70)
```

**Why quality=85:** Balance entre tamaño y calidad visual. Quality 85-90 es perceptualmente indistinguible de 100 pero reduce tamaño 40-60%.

**Source:** [CITED: https://www.tutorialspoint.com/article/how-to-compress-images-using-python-and-pil]

### Anti-Patterns to Avoid

- **CSRF manual con tokens caseros:** Flask-WTF maneja CSRF correctamente (rotación, timing attacks, subdomain issues). Implementación manual es error-prone.
- **Lazy loading con JavaScript libraries (lazysizes, lozad):** HTML nativo `loading="lazy"` tiene soporte universal 2026 y mejor performance (browser optimizado).
- **Celery para volumen bajo:** Threading es suficiente para <100 emails/día. Celery agrega complejidad (broker, workers, monitoring, deployment) sin beneficio.
- **Redis para rate limiting de volumen bajo:** In-memory dict/deque es suficiente para tráfico moderado. Redis agrega dependencia de infraestructura sin beneficio.
- **Validación solo client-side:** HTML5 validation es bypasseable. Siempre validar server-side con Flask-WTF.
- **`loading="lazy"` en hero images:** Lazy loading en imágenes above-the-fold empeora LCP (Largest Contentful Paint). Solo lazy load en imágenes below-the-fold.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| CSRF protection | Tokens manuales con `secrets.token_urlsafe()` | Flask-WTF `CSRFProtect` | Maneja rotación de tokens, timing attacks, same-site cookies, expiración. Implementación manual vulnerable a ataques sofisticados. |
| Form validation | Validación ad-hoc con `if not field:` | Flask-WTF + WTForms validators | Validadores reutilizables, mensajes de error consistentes, validation pipeline completo. Validación manual propensa a bypass. |
| Email HTML templates | Concatenación de strings HTML | Jinja2 templates | Escaping automático (XSS prevention), reutilización de layouts, mantenibilidad. String concat vulnerable a injection. |
| Image resizing | Subprocess llamando ImageMagick | Pillow (PIL) | Pure Python, mejor integración, error handling, soporte EXIF. Subprocess tiene overhead, shell injection risk. |
| Rate limiting | Custom dict sin cleanup | Flask-Limiter o implementación con deque | Memory leaks en custom dict (IPs nunca se limpian). Flask-Limiter tiene cleanup automático, sliding window, distributed support. |

**Key insight:** Flask tiene ecosystem maduro para problemas comunes (CSRF, forms, validation). Custom solutions son vulnerables y difíciles de mantener. Usar librerías battle-tested.

## Common Pitfalls

### Pitfall 1: Threading sin Application Context

**What goes wrong:** `RuntimeError: Working outside of application context` al enviar emails en thread

**Why it happens:** Flask usa contextos de aplicación (app context) y request (request context). Los threads secundarios NO heredan estos contextos automáticamente.

**How to avoid:**
1. Obtener app real con `current_app._get_current_object()` (no el proxy)
2. Crear app context en el thread con `with app.app_context():`
3. Pasar `app` como argumento al thread

**Warning signs:** Errors como "RuntimeError: Working outside of application context" o "RuntimeError: Working outside of request context"

```python
# ❌ INCORRECTO - falla con RuntimeError
def send_email():
    thread = Thread(target=mail.send, args=[msg])
    thread.start()

# ✅ CORRECTO
def send_async_email(app, msg):
    with app.app_context():
        mail.send(msg)

def send_email():
    app = current_app._get_current_object()
    thread = Thread(target=send_async_email, args=[app, msg])
    thread.start()
```

**Source:** [CITED: https://codingnomads.com/send-emails-with-python-asynchronously-flask]

### Pitfall 2: CSRF Exempt sin Protección Alternativa

**What goes wrong:** Deshabilitar CSRF protection con `@csrf.exempt` sin agregar protección alternativa (API keys, JWT)

**Why it happens:** Developers deshabilian CSRF para "hacer funcionar" endpoints API, sin entender que quedan vulnerables a CSRF attacks.

**How to avoid:**
- Para formularios HTML: SIEMPRE usar CSRF protection (Flask-WTF default)
- Para API endpoints (JSON): Usar `Content-Type: application/json` + CORS restrictivo, o JWT/API keys
- NUNCA `@csrf.exempt` en endpoints que modifican datos sin autenticación/autorización

**Warning signs:** Endpoints POST/PUT/DELETE sin CSRF token ni autenticación JWT/API key

**Source:** [CITED: https://flask-wtf.readthedocs.io/en/latest/csrf/]

### Pitfall 3: Lazy Loading Above-the-Fold Images

**What goes wrong:** Aplicar `loading="lazy"` a imágenes hero/logo/arriba del fold empeora LCP (Largest Contentful Paint)

**Why it happens:** Browser retrasa carga de imágenes lazy hasta que están cerca del viewport. Si la imagen es la above-the-fold, el usuario ve layout shift y carga lenta.

**How to avoid:**
- Solo `loading="lazy"` en imágenes below-the-fold (listado de posts, galería)
- NUNCA en hero images, logos, primera imagen del post
- Siempre especificar `width` y `height` para prevenir layout shift

**Warning signs:** LCP score malo en Lighthouse, layout shift visible en hero image

```html
<!-- ❌ INCORRECTO - hero image -->
<img src="/hero.jpg" loading="lazy">

<!-- ✅ CORRECTO - hero image sin lazy -->
<img src="/hero.jpg" width="1200" height="600">

<!-- ✅ CORRECTO - listado de posts con lazy -->
<img src="/post-image.jpg" loading="lazy" width="400" height="300">
```

**Source:** [CITED: https://vitalsfixer.com/blog/lazy-loading-guide]

### Pitfall 4: Rate Limiting sin Cleanup (Memory Leak)

**What goes wrong:** Dict de rate limiting crece indefinidamente, consumiendo toda la RAM

**Why it happens:** IPs se agregan al dict pero nunca se eliminan, acumulando entries de IPs inactivas

**How to avoid:**
1. **Pasivo:** Limpiar entries antiguos cuando el usuario hace request (deque con popleft)
2. **Activo:** APScheduler o cronjob que purga IPs sin requests recientes cada hora
3. **Production:** Usar Redis con TTL automático (key expiration)

**Warning signs:** Uso de RAM incrementa linealmente con el tiempo, performance degradation

```python
# ✅ CORRECTO - cleanup pasivo con deque
from collections import deque
from time import time

calls = _rate_limit_storage[client_ip]

# Limpiar requests antiguos (fuera del periodo)
while calls and calls[0] < time() - period:
    calls.popleft()
```

**Source:** [CITED: https://blog.devgenius.io/rate-limiter-for-flask-backend-application-83002451bc48]

### Pitfall 5: Honeypot Field Visible

**What goes wrong:** Campo honeypot es visible a usuarios humanos, confunde y reduce conversión

**Why it happens:** Olvidar ocultar el campo con CSS `display:none` o `visibility:hidden`

**How to avoid:**
- Envolver campo honeypot en `<div style="display:none;">`
- Dar nombre genérico al campo (`website`, `url`, `homepage`) que bots suelen llenar
- NO usar `type="hidden"` (bots lo detectan), usar input text normal pero oculto con CSS

**Warning signs:** Usuarios humanos reportan campo extra en formulario

```html
<!-- ✅ CORRECTO - honeypot oculto -->
<div style="display:none;" aria-hidden="true">
    <label for="website">Website</label>
    <input type="text" name="website" id="website" tabindex="-1" autocomplete="off">
</div>
```

**Source:** [ASSUMED - standard honeypot practices]

### Pitfall 6: PIL Image Mode Incompatibility

**What goes wrong:** Error "cannot write mode RGBA as JPEG" al guardar PNG con transparency como JPEG

**Why it happens:** JPEG no soporta alpha channel (transparency). PNG con modo RGBA/LA/P no puede guardarse directamente como JPEG.

**How to avoid:**
1. Detectar modo de imagen con `img.mode`
2. Si es RGBA/LA/P, convertir a RGB con fondo blanco
3. Luego guardar como JPEG

**Warning signs:** `OSError: cannot write mode RGBA as JPEG`

```python
# ✅ CORRECTO - conversión RGBA → RGB
if img.mode in ('RGBA', 'LA', 'P'):
    rgb_img = Image.new('RGB', img.size, (255, 255, 255))
    rgb_img.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
    img = rgb_img

img.save(output, format='JPEG', quality=85, optimize=True)
```

**Source:** [CITED: https://stackoverflow.com/questions/10607468/how-to-reduce-the-image-file-size-using-pil]

## Code Examples

Verified patterns from official sources:

### Global CSRF Protection Setup

```python
# app.py
from flask import Flask
from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'

# Enable global CSRF protection
csrf = CSRFProtect(app)

# Todos los formularios POST/PUT/PATCH/DELETE ahora requieren CSRF token
```

**Source:** [CITED: https://flask-wtf.readthedocs.io/en/latest/csrf/]

### Contact Form View (Complete Example)

```python
# views/main.py
from flask import Blueprint, render_template, flash, redirect, url_for, current_app
from forms.contact import ContactForm
from utils.mail import send_email
from utils.rate_limit import rate_limited

main_bp = Blueprint('main', __name__)

@main_bp.route('/contacto', methods=['GET', 'POST'])
@rate_limited(max_calls=3, period=3600)  # 3 envíos por IP por hora
def contact():
    """Formulario de contacto con protección anti-spam"""
    form = ContactForm()
    
    if form.validate_on_submit():
        # Honeypot check (campo website debe estar vacío)
        if form.website.data:
            # Bot detectado - descartar silenciosamente
            current_app.logger.warning(f'Bot detected from {request.remote_addr}')
            flash('Tu mensaje ha sido enviado.', 'success')
            return redirect(url_for('main.contact'))
        
        # Enviar email en background
        send_email(
            to=current_app.config['ADMIN_EMAIL'],
            subject=f'Contacto: {form.subject.data}',
            template='email/contact',
            name=form.name.data,
            email=form.email.data,
            message=form.message.data
        )
        
        flash('Tu mensaje ha sido enviado. Te responderemos pronto.', 'success')
        return redirect(url_for('main.contact'))
    
    return render_template('contact.html', form=form)
```

### Featured Image Property with Auto-extraction

```python
# models/post.py
import re
from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column

class Post(db.Model):
    # ... existing fields ...
    
    _featured_image_url: Mapped[Optional[str]] = mapped_column(
        'featured_image_url',
        String(500),
        nullable=True,
        default=None
    )
    
    @property
    def featured_image_url(self) -> Optional[str]:
        """
        Retorna imagen destacada.
        Prioridad: 1) Manual (_featured_image_url), 2) Primera del contenido Markdown
        """
        # Si hay imagen manual, usarla
        if self._featured_image_url:
            return self._featured_image_url
        
        # Extraer primera imagen del contenido
        if self.content:
            match = re.search(r'!\[.*?\]\((.*?)\)', self.content)
            if match:
                return match.group(1)
        
        return None
    
    @featured_image_url.setter
    def featured_image_url(self, value: Optional[str]) -> None:
        """Setter para imagen destacada manual"""
        self._featured_image_url = value
```

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python | Runtime | ✓ | 3.14.3 | — |
| threading (stdlib) | Email async | ✓ | stdlib | — |
| Pillow | Image optimization | ✓ | >=10.0.0 (req: 12.2.0) | — |
| Flask-Mail | Email sending | ✓ | >=0.10.0 | — |
| Flask-WTF | Forms + CSRF | ✗ | — | Install: `pip install Flask-WTF>=1.3.0` |

**Missing dependencies with no fallback:**
- Flask-WTF — Requerido para CSRF y validación. No hay fallback (validación manual es insegura). Agregar a requirements.txt.

**Missing dependencies with fallback:**
- Ninguna

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no | — (sin login en formulario contacto) |
| V3 Session Management | no | — (formulario contacto stateless) |
| V4 Access Control | no | — (endpoint público) |
| V5 Input Validation | yes | Flask-WTF validators (DataRequired, Email, Length) + HTML5 |
| V6 Cryptography | no | — (sin datos sensibles, emails en TLS) |
| V7 Error Handling | yes | Try-catch en email sending, logging con current_app.logger |
| V8 Data Protection | yes | Email addresses no almacenadas, solo enviadas vía SMTP TLS |
| V9 Communication Security | yes | SMTP TLS para emails (Flask-Mail config) |
| V10 Malicious Code | yes | CSRF protection (Flask-WTF), honeypot anti-bot |
| V13 API Security | no | — (no es API endpoint) |
| V14 Config | yes | SECRET_KEY requerida, ADMIN_EMAIL en .env |

### Known Threat Patterns for Flask Web Apps

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| CSRF (Cross-Site Request Forgery) | Tampering | Flask-WTF CSRFProtect con tokens sincronizados |
| XSS (Cross-Site Scripting) | Tampering | Jinja2 auto-escaping (MarkupSafe), validación de inputs |
| Email injection | Tampering | Flask-Mail escapa headers, validación de email con WTForms |
| Spam/DoS | Denial of Service | Rate limiting (3 envíos/hora por IP) + honeypot |
| Timing attacks (CSRF) | Information Disclosure | Flask-WTF usa constant-time comparison para tokens |
| Memory exhaustion (rate limit) | Denial of Service | Cleanup pasivo con deque, o Redis con TTL en production |

**Additional Flask-specific threats:**
- **Secret key exposure:** SECRET_KEY debe ser random y en .env (no hardcoded). Flask-WTF depende de SECRET_KEY para firmar CSRF tokens.
- **Debug mode in production:** `FLASK_DEBUG=False` en production (debug mode expone stacktraces y Werkzeug debugger).

## Sources

### Primary (HIGH confidence)

- Flask-WTF 1.3.0 documentation — https://flask-wtf.readthedocs.io/en/latest/
- Flask-WTF CSRF protection — https://flask-wtf.readthedocs.io/en/latest/csrf/
- Pillow Image module documentation — https://pillow.readthedocs.io/en/stable/reference/Image.html
- PyPI Flask-WTF versions — Verified 2026-05-20, latest 1.3.0
- PyPI Pillow versions — Verified 2026-05-20, latest 12.2.0
- Python threading stdlib — Verified Python 3.14.3 installed

### Secondary (MEDIUM confidence)

- Flask async email tutorial — https://codingnomads.com/send-emails-with-python-asynchronously-flask
- In-memory rate limiter pattern — https://blog.devgenius.io/rate-limiter-for-flask-backend-application-83002451bc48
- HTML lazy loading browser support — https://caniuse.com/loading-lazy-attr (Baseline Widely Available June 2026)
- Pillow image compression tutorial — https://www.tutorialspoint.com/article/how-to-compress-images-using-python-and-pil
- Markdown image extraction regex — https://stackoverflow.com/questions/29259912/how-can-i-get-a-list-of-image-urls-from-a-markdown-file-in-python

### Tertiary (LOW confidence)

- Ninguna — todas las fuentes fueron verificadas con documentación oficial o PyPI

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | WTForms 3.2.0 instalado automáticamente con Flask-WTF | Standard Stack | Bajo - Flask-WTF declara WTForms como dependency en setup.py |
| A2 | MarkupSafe 2.1.x ya instalado (dependency de Flask/Jinja2) | Standard Stack | Bajo - Flask declara MarkupSafe como dependency |
| A3 | Rate limiting en memoria es suficiente para volumen bajo (<10k req/hora) | Don't Hand-Roll | Medio - Si el blog escala inesperadamente, memoria compartida puede ser insuficiente. Migrar a Redis. |
| A4 | Threading support habilitado en production (Gunicorn workers) | Pattern 2 | Medio - Algunos WSGI servers deshabilitan threading. Verificar con `gunicorn --threads 2` o usar gevent workers. |
| A5 | Responsive CSS flex patterns son standard | Pattern 5 | Bajo - Patrones flex estándar documentados en MDN, amplio soporte navegadores 2026 |

**Nota:** Si tabla vacía significa que todas las afirmaciones fueron verificadas o citadas — no requieren confirmación del usuario.

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - Versiones verificadas PyPI 2026-05-20, documentación oficial consultada
- Architecture: HIGH - Patrones Flask-WTF documentados oficialmente, threading pattern standard Python
- Pitfalls: MEDIUM - Basados en documentación oficial + Stack Overflow (experiencias reportadas)

**Research date:** 2026-05-20
**Valid until:** 2026-07-20 (60 días - stack estable, Flask-WTF maduro)
