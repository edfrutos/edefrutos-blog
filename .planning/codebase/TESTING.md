# Testing Patterns

**Analysis Date:** 2026-05-20

## Test Framework

**Runner:**
- No se detectó framework de testing formal (pytest, unittest, nose)
- Tests ejecutados directamente con Python: `.venv/bin/python test_functional.py`
- Test file: `test_functional.py` (125 líneas, 29 tests)

**Assertion Library:**
- Assertions manuales con función helper `check()`
- No usa unittest.TestCase ni pytest assertions
- Acumulación de resultados en lista global `results = []`

**Run Commands:**
```bash
.venv/bin/python test_functional.py  # Ejecutar todos los tests
```

**Exit Code:**
- `sys.exit(0)` si todos los tests pasan
- `sys.exit(1)` si algún test falla

## Test File Organization

**Location:**
- Test funcional en raíz del proyecto: `test_functional.py`
- Directorio `tests/` vacío (sin tests implementados)

**Naming:**
- Prefijo `test_` para archivos de test: `test_functional.py`
- No hay convención de naming para funciones (no usa funciones de test individuales)

**Structure:**
```
edefrutos-blog/
├── test_functional.py      # Batería funcional end-to-end
└── tests/                  # Directorio vacío
```

## Test Structure

**Suite Organization:**
```python
# Setup inicial
app = create_app('development')
app.config['TESTING'] = True
app.config['WTF_CSRF_ENABLED'] = False
results = []

# Helper de assertion
def check(label, condition, detail=''):
    icon = '✅' if condition else '❌'
    print(f"{icon} {label:<45} {detail}")
    results.append(condition)

# Tests dentro de un contexto único
with app.test_client() as c:
    # Test 1: Login
    r = c.post('/auth/login', data={...})
    check("Login admin → 302", r.status_code == 302, str(r.status_code))
    
    # Test 2-N: Otros tests
    # ...

# Resumen final
total = len(results)
passed = sum(results)
print(f"Resultado: {passed}/{total} tests pasados")
sys.exit(0 if passed == total else 1)
```

**Patterns:**
- Un único bloque `with app.test_client() as c:` para toda la batería
- Tests secuenciales que mantienen estado de sesión (login persiste)
- Función helper `check(label, condition, detail)` para todas las assertions
- Formato de output: emoji + label alineado (45 chars) + detalle
- Contador acumulativo de éxitos/fallos

## Mocking

**Framework:** No se usa mocking

**Patterns:**
- Tests funcionales end-to-end sin mocks
- Dependencias reales: base de datos SQLite en memoria (para testing) o development
- SMTP no mockeado: se intenta envío real pero errores son silenciados con try-except

**What to Mock:**
- No aplicable actualmente

**What NOT to Mock:**
- Base de datos: se usa SQLite real
- File system: se usan archivos reales en `static/uploads/`
- Flask app: instancia real con `create_app('development')`

## Fixtures and Factories

**Test Data:**
- Usuario admin creado automáticamente por `_seed_admin()` en `app.py`
- Credenciales hardcodeadas en test: `username='admin', password='34Maf15si'`
- Imágenes generadas in-memory con Pillow:

```python
from PIL import Image
import io

# Generar imagen JPEG para test
img = Image.new('RGB', (200, 150), color=(102, 126, 234))
buf = io.BytesIO()
img.save(buf, 'JPEG')
buf.seek(0)

# Usar en upload
r = c.post('/admin/upload-image',
           data={'image': (buf, 'test.jpg')},
           content_type='multipart/form-data')
```

**Location:**
- Fixtures inline en el archivo de test
- No hay archivos de fixtures externos
- No se usa factory pattern

## Coverage

**Requirements:** No especificado

**View Coverage:**
- No se ejecuta análisis de coverage
- Coverage manual estimado basado en `test_functional.py`:
  - Rutas públicas: `/blog`, `/health`, `/metrics`, `/info`, `/api/status`, `/api/posts` ✅
  - Rutas de auth: `/auth/login`, `/auth/register`, `/auth/forgot-password`, `/auth/profile` ✅
  - Rutas de admin: `/admin/`, `/admin/users`, `/admin/users/1/edit`, `/admin/export`, `/admin/post/new` ✅
  - Upload de imagen: `/admin/upload-image` ✅
  - Post detail: `/post/<slug>` ✅
  - Logout: `/auth/logout` ✅
  - Error pages: 404 ✅

## Test Types

**Unit Tests:**
- No implementados
- No hay tests de funciones individuales o métodos de modelo

**Integration Tests:**
- No implementados formalmente
- Tests funcionales cubren integración de facto

**E2E Tests:**
- Implementados en `test_functional.py`
- Cobertura: 29 tests end-to-end
- Áreas cubiertas:
  1. Autenticación (login/logout)
  2. Páginas públicas
  3. Panel de administración
  4. CRUD de posts
  5. API REST
  6. Upload de imágenes (editor y avatar)
  7. Gestión de usuarios
  8. Error handling (404, 400)
  9. Protección de rutas post-logout

## Common Patterns

**Async Testing:**
- No aplica (Flask síncrono, no se usan coroutines)

**HTTP Testing:**
```python
# GET request
r = c.get('/blog')
check("GET /blog", r.status_code == 200, str(r.status_code))

# POST request con form data
r = c.post('/auth/login', data={'username':'admin', 'password':'secret'})
check("Login admin → 302", r.status_code == 302, str(r.status_code))

# POST con follow_redirects
r = c.post('/admin/post/new', data={...}, follow_redirects=True)
check("POST /admin/post/new (publicar)", r.status_code == 200)

# POST multipart/form-data (file upload)
r = c.post('/admin/upload-image',
           data={'image': (buf, 'test.jpg')},
           content_type='multipart/form-data')
```

**JSON Response Testing:**
```python
r = c.get('/api/posts')
data = json.loads(r.data)
count = len(data.get('posts', []))
check("GET /api/posts (tiene posts)", count >= 1, f"{count} posts")
```

**File Upload Testing:**
```python
# Crear imagen in-memory
img = Image.new('RGB', (200, 150), color=(102, 126, 234))
buf = io.BytesIO()
img.save(buf, 'JPEG')
buf.seek(0)

# Upload como multipart
r = c.post('/admin/upload-image',
           data={'image': (buf, 'test.jpg')},
           content_type='multipart/form-data')

# Validar respuesta JSON
resp = json.loads(r.data)
ok = 'filePath' in resp.get('data', {})
check("POST /admin/upload-image", ok, resp.get('data', {}).get('filePath'))
```

**File System Verification:**
```python
# Verificar que archivo se guardó en disco
avatars = [f for f in os.listdir('static/uploads/avatars') if f != '.gitkeep']
check("Avatar guardado en disco", len(avatars) > 0, avatars[0] if avatars else 'NINGUNO')

# Verificar que archivo se eliminó
avatars_after = [f for f in os.listdir('static/uploads/avatars') if f != '.gitkeep']
check("DELETE avatar (vuelve a inicial)", len(avatars_after) == 0,
      'OK' if not avatars_after else f"Quedan: {avatars_after}")
```

**Session State Testing:**
```python
# Login establece sesión (sin follow_redirects para que cookie se establezca)
r = c.post('/auth/login', data={'username':'admin','password':'secret'})

# Requests subsecuentes usan la sesión establecida
r = c.get('/admin/')  # Accede a ruta protegida con sesión activa

# Logout cierra sesión
r = c.get('/auth/logout', follow_redirects=True)

# Verificar protección post-logout
r = c.get('/admin/')
check("GET /admin/ post-logout → 302", r.status_code == 302)
```

**Error Testing:**
```python
# Test error 404
r = c.get('/ruta-inexistente')
check("GET /ruta-inexistente → 404", r.status_code == 404, str(r.status_code))

# Test validación de imagen inválida → 400
r = c.post('/admin/upload-image',
           data={'image': (io.BytesIO(b'no soy imagen'), 'fake.jpg')},
           content_type='multipart/form-data')
resp = json.loads(r.data)
check("Upload imagen inválida → 400", r.status_code == 400, resp.get('error', ''))
```

## Test Configuration

**App Configuration for Testing:**
```python
app = create_app('development')  # Usa DevelopmentConfig
app.config['TESTING'] = True     # Activa modo testing
app.config['WTF_CSRF_ENABLED'] = False  # Desactiva CSRF para tests
```

**Testing Config Class:**
- Definida en `config/config.py` como `TestingConfig`
- Base de datos en memoria: `sqlite:///:memory:`
- CSRF desactivado: `WTF_CSRF_ENABLED = False`
- Debug activado: `DEBUG = True`
- No se usa en `test_functional.py` (usa 'development' en su lugar)

## Test Output Format

**Console Output:**
```
✅ Login admin → 302                             302
✅ GET /blog                                     200
✅ GET /health                                   200
...
❌ Upload imagen inválida → 400                  {'error': 'Invalid image'}

=======================================================
  Resultado: 28/29 tests pasados ⚠️
=======================================================
```

**Success Indicators:**
- ✅ para tests que pasan
- ❌ para tests que fallan
- ✅ si todos pasan, ⚠️ si hay fallos

## Gaps in Testing

**Missing Test Coverage:**
- No hay tests unitarios de modelos (User, Post)
- No hay tests de utils (mail, wxr, logging)
- No hay tests de validaciones individuales
- No hay tests de seguridad (SQL injection, XSS)
- No hay tests de edge cases (concurrencia, límites)
- No hay tests del flujo de recuperación de contraseña completo
- No hay tests del flujo de aprobación de usuarios
- No hay tests de exportación WXR
- Tests de email silenciados (no se verifica envío real)
- No hay tests de Flask-Migrate

**Recommended Additions:**
- Implementar pytest para estructura de tests más robusta
- Añadir tests unitarios para modelos con pytest
- Añadir tests de validación con parametrize
- Implementar coverage reporting con pytest-cov
- Añadir tests de seguridad con OWASP guidelines
- Mockear SMTP para tests de email
- Tests de integración de base de datos con fixtures
- Tests de permisos y roles

---

*Testing analysis: 2026-05-20*
