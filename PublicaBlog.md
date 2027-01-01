# PublicaBlog

> Escribe una vez, publica en tu blog y envíalo a tus otros sitios.

Blog con su propio panel: las entradas se escriben en Markdown, se publican en tu blog y se pueden enviar a tus sitios WordPress. Con ayuda de IA opcional. Construido con Flask, SQLite y Docker.

---

## Índice

1. [Descripción](#descripción)
2. [Requisitos](#requisitos)
3. [Instalación](#instalación)
4. [Configuración](#configuración)
5. [Primer arranque](#primer-arranque)
6. [Uso](#uso)
7. [Estructura del proyecto](#estructura-del-proyecto)
8. [API REST](#api-rest)
9. [Exportación a WordPress](#exportación-a-wordpress)
10. [Docker](#docker)
11. [Solución de problemas](#solución-de-problemas)
12. [Despliegue en producción](#despliegue-en-producción)

---

## Despliegue en producción

Para desplegar en un servidor con **Plesk Obsidian + Ubuntu + MariaDB**, consulta la guía completa:

📄 **[DEPLOY.md](DEPLOY.md)**

Cubre: estructura de directorios, virtualenv, Gunicorn como servicio systemd, Nginx como proxy inverso en Plesk, SSL con Let's Encrypt y script de actualización.

**Monitorización de errores (opcional):** configura `SENTRY_DSN` en `.env` para enviar excepciones a [Sentry](https://sentry.io). Crea un proyecto Flask en Sentry, copia el DSN y opcionalmente `SENTRY_ENVIRONMENT=production`. Los eventos incluyen el tag `request_id` (mismo valor que el header `X-Request-ID` y los logs structlog). Sin `SENTRY_DSN` la integración no se activa y no hay overhead.

**Rate limiting compartido (opcional):** configura `REDIS_URL` en `.env` para que el límite del formulario de contacto (3 POST/h por IP) se comparta entre todos los workers Gunicorn. Sin `REDIS_URL` el límite es in-memory por proceso — exacto con el worker único que usa la imagen; con varios workers el límite efectivo se multiplica por el número de procesos.

---

## Descripción

Aplicación web completa que funciona como blog personal con CMS integrado. Las entradas se escriben en **Markdown** y se renderizan en HTML. Leer el blog no requiere cuenta. Las cuentas las crea o invita un administrador; el registro público es opcional y requiere su aprobación.

**Funcionalidades principales:**

- Blog público con paginación, buscador, páginas por etiqueta, RSS, sitemap y contador de vistas
- «Sigue leyendo» al final de cada entrada: hasta tres con etiquetas en común
- Editor Markdown enriquecido (EasyMDE) con vista previa en tiempo real
- Subida de imágenes al servidor desde el editor (JPG, PNG, GIF, WEBP)
- Maquetación de imágenes con clases CSS: izquierda, derecha, centrada, ancho completo
- Panel de administración para gestionar posts y usuarios
- Perfil de usuario con foto de avatar (subida, preview y eliminación)
- Cuentas creadas o invitadas por un administrador; registro público opcional, con aprobación
- Edición completa de usuarios desde el panel de administración
- Recuperación de contraseña por email (Gmail App Password)
- Publicación programada por fecha y hora
- Envío de entradas a tus sitios WordPress, con aviso cuando hay cambios sin enviar
- Asistente de IA opcional: borradores, correcciones y plan inicial del blog; nada se publica sin revisarlo
- Formulario de contacto con protección contra el correo basura
- Exportación de posts a formato WXR para importar en WordPress
- API REST pública para listar y consultar posts
- Health check y métricas del sistema
- Dockerizada y lista para producción con Gunicorn

---

## Requisitos

### Desarrollo local

| Requisito | Versión mínima |
|---|---|
| Python | 3.11 |
| pip | cualquiera |

### Producción (Docker)

| Requisito | Versión mínima |
|---|---|
| Docker | 20.x |

### Cuenta de email (opcional pero recomendado)

Cuenta de Gmail con **verificación en dos pasos** activada para generar un App Password. Necesario para el envío de emails de aprobación y recuperación de contraseña.

---

## Instalación

### Opción A — Desarrollo local (recomendado para empezar)

```bash
# 1. Clonar o descargar el proyecto
git clone https://github.com/edfrutos/publicablog
cd publicablog

# 2. Crear entorno virtual
python3 -m venv .venv
source .venv/bin/activate          # macOS / Linux
# .venv\Scripts\activate           # Windows

# 3. Instalar dependencias
pip install -r requirements.txt
```

### Opción B — Docker

```bash
# Construir imagen local
docker build -t flask-blog .

# O usar la imagen publicada en Docker Hub
docker pull edefrutos/publicablog:latest
```

---

## Configuración

### 1. Crear el fichero `.env`

Copia la plantilla y edítala:

```bash
cp .env.example .env
```

Contenido mínimo para desarrollo local:

```dotenv
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=<genera-una-clave-segura>
DATABASE_URL=sqlite:///app.db
HOST=0.0.0.0
PORT=5003
FLASK_RUN_PORT=5003
```

> **Puerto 5003:** es el puerto estándar del proyecto (README, Docker, enlaces en emails). Define `PORT` y `FLASK_RUN_PORT` para que `python app.py` y `flask run` escuchen en el mismo puerto. Ver [Puerto de desarrollo](#puerto-de-desarrollo-5003).

### 2. Generar la SECRET\_KEY

```bash
source .venv/bin/activate
python -c "import secrets; print(secrets.token_hex(32))"
```

Copia el resultado en `SECRET_KEY` del `.env`.

### 3. Configurar email con Gmail (App Password)

1. Ve a [myaccount.google.com/security](https://myaccount.google.com/security)
2. Activa **Verificación en dos pasos** si no la tienes
3. Ve a [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
4. Nombre: `flask-blog` → **Crear**
5. Copia la contraseña de 16 caracteres que aparece

Añade al `.env`:

```dotenv
MAIL_USERNAME=tu_cuenta@gmail.com
MAIL_PASSWORD=abcdefghijklmnop     # sin espacios
MAIL_DEFAULT_SENDER=tu_cuenta@gmail.com
```

> Sin estas variables el blog funciona igualmente, pero no se enviarán emails de aprobación ni de recuperación de contraseña.

### 4. URL pública del sitio (`SITE_URL`)

Para meta Open Graph y Twitter Card (previews al compartir posts), define la URL absoluta del sitio **sin barra final**:

```dotenv
SITE_URL=https://blog.tudominio.com
```

En desarrollo local el valor por defecto es `http://localhost:5003`. En producción configúralo con el dominio real (ver también `DEPLOY.md`).

---

## Type Checking

Este proyecto usa [Pyright](https://github.com/microsoft/pyright) en modo strict para type checking. Type hints previenen errores en runtime y mejoran la experiencia de desarrollo con autocompletion y error detection.

### Ejecutar localmente

Instalar Pyright (requiere Node.js):

```bash
npm install -g pyright
```

Ejecutar type checking:

```bash
pyright
```

**Expected:** Zero warnings en `models/`, `views/`, `utils/`. Posibles warnings de librerías third-party sin type stubs (ignorar).

### Configuración

- **pyrightconfig.json** — Configuración strict mode con Python 3.11
- **CI** — GitHub Actions ejecuta Pyright automáticamente en PRs
- **Bloqueante** — PRs con type errors NO pueden mergearse a main

### Resolver type errors

Si Pyright reporta errors:

1. Leer el mensaje de error — Pyright es muy específico
2. Agregar type hints faltantes en signature de función
3. Verificar que imports de typing son correctos
4. Si es error de librería externa sin stubs, considerar `# type: ignore` con comentario (ver decisión D-04)

### Decisiones de diseño

- **Pyright sobre mypy** — 97.8% PEP-484 conformance vs 58.3% mypy
- **Strict mode** — Maximum enforcement desde día 1
- **SQLAlchemy 2.0 `Mapped[]`** — Type-safe ORM columns
- **Flask `ResponseReturnValue`** — Type-safe view returns
- **Pipe operator `|`** — Python 3.11+ syntax para unions

---

## Tests (pytest)

La batería funcional vive en `tests/integration/test_functional.py` (31 comprobaciones HTTP, paridad con el script histórico). Usa `create_app('testing')` (SQLite en memoria, CSRF desactivado) y el usuario seed `admin` / contraseña documentada en `tests/conftest.py`.

### Ejecutar

```bash
.venv/bin/pip install -r requirements.txt
.venv/bin/pytest -v
```

Solo integración:

```bash
.venv/bin/pytest tests/integration/test_functional.py -v
```

### Compatibilidad

`python test_functional.py` sigue funcionando pero está **deprecado**: redirige a pytest con un aviso.

### Estructura

- `tests/conftest.py` — fixtures `app`, `client`, `admin_user`, `logged_in_client`
- `tests/integration/` — flujos HTTP end-to-end (funcional, CSRF, contacto, health)
- `tests/integration/conftest.py` — `csrf_client`, `extract_csrf_token`, limpieza rate limit
- `pytest.ini` — `testpaths = tests`

### Cobertura (fase 5 — TEST-06)

Alcance: solo `models/` y `utils/`. Excluidos del denominador: `utils/mail.py`, `utils/wxr.py`, `utils/logging_config.py` (configurado en `.coveragerc`). Umbral mínimo: **70%**.

```bash
.venv/bin/pytest tests/ --cov --cov-report=term-missing --cov-fail-under=70
```

Solo unitarios (desarrollo rápido):

```bash
.venv/bin/pytest tests/unit/ --cov --cov-report=term-missing --cov-fail-under=70
```

`pytest.ini` no incluye `--cov` en `addopts` (ejecución rápida por defecto; gate explícito arriba). Reporte HTML opcional: añadir `--cov-report=html` (salida en `htmlcov/`, ya en `.gitignore`).

**CI:** Cinco workflows, todos lanzables a mano con `gh workflow run <fichero> --ref main`. Tests y Type Checking corren en cada PR y push a `main`; E2E en cada PR; PostgreSQL y benchmarks solo a mano: [`.github/workflows/tests.yml`](.github/workflows/tests.yml) (`pytest tests/ --cov --cov-report=term-missing --cov-fail-under=70`), [`.github/workflows/type-check.yml`](.github/workflows/type-check.yml) (Pyright), [`.github/workflows/e2e.yml`](.github/workflows/e2e.yml) (Playwright headless), [`.github/workflows/postgresql.yml`](.github/workflows/postgresql.yml) (integración PostgreSQL 16, marcador `postgresql`), y [`.github/workflows/benchmarks.yml`](.github/workflows/benchmarks.yml) (latencia HTTP opt-in, marcador `benchmark`). Integración focalizada SQLite: `tests/integration/test_auth_csrf.py`, `test_contact.py`, `test_health.py` (CSRF on vía `tests/integration/conftest.py`; el `tests/conftest.py` raíz mantiene CSRF off para la batería funcional).

### PostgreSQL (opt-in, INFRA-02)

Requiere PostgreSQL accesible y `psycopg` (incluido en `requirements.txt`).

```bash
export TEST_DATABASE_URL=postgresql+psycopg://pguser:pgpass@localhost:5432/flaskblog_ci
.venv/bin/pytest -o addopts="-ra" -m postgresql tests/integration/test_postgresql.py -v
```

- Marcador `postgresql` excluido del run por defecto (`pytest.ini`)
- Sin `TEST_DATABASE_URL`, la suite se omite (`pytest.skip`)
- CI: job dedicado con service container `postgres:16` (ver `postgresql.yml`)
- Deploy producción PG: ver `DEPLOY.md` apéndices 14–15

### Benchmarks (opt-in, TEST-11)

Latencia server-side en `/`, `/blog` y `/post/bench-webp-post` vía pytest-benchmark.

```bash
.venv/bin/pytest -o addopts="-ra" -m benchmark tests/benchmarks/ -v \
  --benchmark-columns=min,max,mean,median
```

- Marcador `benchmark` excluido del run por defecto (`pytest.ini`)
- Baseline JPEG vs WebP: [`.planning/intel/WEBP-ROUTE-BENCHMARKS.md`](.planning/intel/WEBP-ROUTE-BENCHMARKS.md)
- CI: job smoke en [`benchmarks.yml`](.github/workflows/benchmarks.yml) (sin gate de regresión de latencia)

### E2E (Playwright)

- Requiere dependencias de `requirements.txt` y el navegador Chromium: `.venv/bin/playwright install chromium`
- Suite bajo `tests/e2e/`; marcador `e2e` (excluida del `pytest` habitual por `pytest.ini`)
- Ejecutar solo pruebas en navegador:

```bash
.venv/bin/pytest -o addopts="-ra" -m e2e tests/e2e/ -v
```

(`pytest.ini` excluye `e2e` del run por defecto; hay que anular `addopts` al ejecutar solo browser.)

- Depuración con ventana visible: `.venv/bin/pytest -o addopts="-ra" -m e2e tests/e2e/ --headed -v`
- App bajo prueba: `create_app('testing')` en servidor local efímero (no usa el puerto 5003 del servidor de desarrollo)
- Credenciales seed: usuario `admin`, contraseña `admin123`
- Flujos cubiertos: login admin, publicar post, formulario de contacto (`tests/e2e/test_*.py`)
- **CI:** [`.github/workflows/e2e.yml`](.github/workflows/e2e.yml) — mismo comando que arriba en Ubuntu headless (`playwright install --with-deps chromium` en el job)

Ver `.planning/phases/01-type-hints-foundation/01-CONTEXT.md` para más detalles.

---

## Primer arranque

### 1. Iniciar el servidor

```bash
source .venv/bin/activate
python app.py
```

La aplicación estará disponible en `http://localhost:5003`.

Alternativa con el CLI de Flask (mismo puerto si `.env` incluye `FLASK_RUN_PORT=5003`):

```bash
source .venv/bin/activate
flask run
# o explícito: flask run --port 5003
```

La base de datos SQLite (`instance/app.db`) se crea en el primer arranque mediante migraciones Alembic (`flask db upgrade`), junto con un usuario `admin`. Con `FLASK_ENV=development` (como en `.env.example`) su contraseña es `admin123`; con cualquier otro valor, o sin `FLASK_ENV`, solo se crea si defines `ADMIN_SEED_PASSWORD`; si no, no se crea (el log lo avisa con `admin_seed_skipped`) y debes usar `python create_admin.py`.

### Migraciones (Flask-Migrate)

```bash
source .venv/bin/activate
export FLASK_APP=app.py   # también en .env.example

# Crear revisión tras cambiar modelos
flask db migrate -m "descripción del cambio"

# Aplicar migraciones pendientes
flask db upgrade
```

En desarrollo, `python app.py` aplica `upgrade` al arrancar. En tests (`TestingConfig`), el schema usa `create_all()` en SQLite `:memory:`.

> **Brownfield:** si `instance/app.db` existía antes del baseline, ejecuta `flask db stamp head` una vez (ver [DEPLOY.md](DEPLOY.md) §7).

> **Cambia la contraseña del admin** en cuanto puedas desde el panel o usando el script `create_admin.py`.

### 2. Crear un administrador adicional (opcional)

El script interactivo pide los datos por teclado y oculta la contraseña:

```bash
source .venv/bin/activate
python create_admin.py
```

Solicita: usuario, email, contraseña (con confirmación), nombre y apellidos opcionales.

### 3. Configurar email (Gmail App Password)

Copia `.env.example` a `.env` y rellena:

```bash
MAIL_USERNAME=tu_cuenta@gmail.com
MAIL_PASSWORD=xxxxxxxxxxxxxxxx    # App Password de 16 caracteres (sin espacios)
MAIL_DEFAULT_SENDER=tu_cuenta@gmail.com
ADMIN_EMAIL=tu_cuenta@gmail.com   # Destinatario del formulario /contacto
```

**Obtener App Password:** [Cuenta Google → Seguridad](https://myaccount.google.com/security) → Verificación en 2 pasos activada → [Contraseñas de aplicaciones](https://myaccount.google.com/apppasswords) → crear una para «flask-blog».

**Comprobar configuración** (con sesión de administrador; sin ella, `/health` solo indica estado, BD y versión):

| URL | Qué valida |
|-----|------------|
| `/health` | BD + presencia de variables `MAIL_*` y `ADMIN_EMAIL` |
| `/health/email` | Igual, sin probar SMTP |
| `/health/email?probe=1` | Login SMTP real (más lento; útil tras cambiar credenciales) |

Los envíos (contacto, recuperación de contraseña, aprobaciones) se procesan en **segundo plano** y no bloquean la respuesta HTTP.

---

## Uso

### Acceso público

| URL | Descripción |
|---|---|
| `/blog` | Listado de posts publicados con paginación |
| `/buscar?q=<texto>` | Buscador por título, resumen, etiquetas y texto (sin distinguir tildes ni mayúsculas) |
| `/etiqueta/<slug>` | Posts publicados con una etiqueta |
| `/feed.xml` | Canal RSS con el texto completo de los 20 últimos posts |
| `/sitemap.xml` | Sitemap XML dinámico para buscadores |
| `/robots.txt` | Directivas para crawlers e índice del sitemap |
| `/post/<slug>` | Post individual (Markdown renderizado a HTML) |
| `/auth/register` | Formulario de registro, solo con `REGISTRATION_ENABLED=true` (la cuenta queda pendiente de aprobación) |
| `/auth/login` | Inicio de sesión (usuario o email + contraseña) |
| `/auth/forgot-password` | Solicitar recuperación de contraseña por email |
| `/contacto` | Formulario de contacto público |

### Panel de administración (solo admins)

| URL | Descripción |
|---|---|
| `/admin/` | Dashboard de posts |
| `/health/email` | Estado de configuración SMTP (añadir `?probe=1` para probar login) |
| `/metrics`, `/info` | Versión y datos técnicos |
| `/admin/post/new` | Crear nuevo post con editor EasyMDE |
| `/admin/post/<id>/edit` | Editar post existente |
| `/admin/post/<id>/preview` | Vista previa, también de borradores |
| `/admin/post/<id>/send` | Enviar a un destino WordPress |
| `/admin/post/ai` | Crear un borrador con IA |
| `/admin/destinations` | Sitios WordPress: alta, edición y prueba de conexión |
| `/admin/blog/settings` | Nombre y textos del blog |
| `/admin/blog/ai` | Crear blog con IA |
| `/admin/users/new` | Crear una cuenta o invitar por correo |
| `/admin/users` | Lista de usuarios con filtros y acciones |
| `/admin/users/<id>/edit` | Edición completa de un usuario |
| `/admin/export` | Exportar posts a WordPress (WXR) |
| `/admin/upload-image` | Endpoint de subida de imágenes (POST, uso interno del editor) |

### Perfil de usuario (cualquier usuario autenticado)

| URL | Descripción |
|---|---|
| `/auth/profile` | Editar nombre, email, contraseña y foto de avatar |
| `/auth/profile/delete-avatar` | Eliminar foto de perfil (POST) |

### Flujo de registro de usuarios

El registro público viene cerrado: las cuentas se crean o se invitan en `/admin/users/new`. Para abrirlo, define
`REGISTRATION_ENABLED=true` en el entorno y reinicia. Con él abierto:

```
Usuario se registra en /auth/register
        ↓
Cuenta creada con estado "pendiente"
        ↓
Admin recibe email de notificación
        ↓
Admin aprueba o rechaza en /admin/users
        ↓
Usuario recibe email con el resultado
        ↓
Si aprobado → puede iniciar sesión
```

Cualquier cuenta puede editar su perfil. El panel (entradas, usuarios, destinos y exportación) es solo para
administradores: no hay un papel intermedio de autor.

### Enviar a WordPress

1. Define `DESTINATION_SECRET_KEY` (cómo generarla, en `.env.example`) y reinicia. Cifra las contraseñas guardadas.
2. En WordPress, crea una **contraseña de aplicación** en el perfil de tu usuario.
3. En **Destinos → Nuevo destino**, pon la dirección (solo `https://`), el usuario y esa contraseña, y prueba la conexión.
4. Abre una entrada, pulsa **Enviar a…** y confirma que la has revisado.

Por defecto llega como borrador. Al reenviarla se actualiza la misma entrada. Las imágenes del texto se enlazan a tu
blog, así que `SITE_URL` debe ser la dirección pública.

### Ayuda de IA (opcional)

Define `ANTHROPIC_API_KEY` y reinicia. Anthropic cobra aparte por el uso. Sin clave, o con `AI_PROVIDER=none`, el blog
funciona igual y esas acciones aparecen desactivadas. Lo que propone la IA hay que revisarlo y guardarlo a mano.

### Recuperación de contraseña

```
Usuario va a /auth/forgot-password e introduce su email
        ↓
Recibe email con enlace válido durante 1 hora
        ↓
Accede al enlace → introduce nueva contraseña
        ↓
Puede iniciar sesión con la nueva contraseña
```

### Editor de posts (EasyMDE)

El editor es **EasyMDE** con barra de herramientas completa y vista previa en tiempo real:

| Función | Cómo usarla |
|---|---|
| Vista previa | Botón `side-by-side` — Markdown a la izquierda, resultado a la derecha |
| Pantalla completa | Botón `fullscreen` |
| Autoguardado | Cada 5 segundos en localStorage (no requiere acción) |
| **Subir imagen** | Botón 📤 → selector de ficheros → se sube y se inserta automáticamente |
| **Imagen por URL** | Botón 🖼 → pegar URL externa |

#### Markdown soportado

```markdown
# Título H1
## Sección H2

Párrafo con **negrita**, *cursiva* y `código inline`.

- Lista
- de elementos

```python
print("bloque de código con resaltado")
```

| Columna 1 | Columna 2 |
|---|---|
| Dato | Dato |

> Cita en bloque

```

#### Imágenes — subida y maquetación

1. Pulsa el botón **📤** en la barra del editor
2. Elige la imagen (JPG, PNG, GIF, WEBP · máx 5 MB)
3. Se sube al servidor y aparece en el editor:
   ```markdown
   ![nombre](/static/uploads/abc123.jpg)
   ```

4. Añade una clase al final para maquetar:

| Clase | Efecto |
|---|---|
| `{.left}` | Flota a la izquierda, el texto rodea por la derecha (45% ancho) |
| `{.right}` | Flota a la derecha, el texto rodea por la izquierda (45% ancho) |
| `{.center}` | Centrada, sin texto alrededor (80% ancho) |
| `{.full}` | Ancho completo del artículo (100%) |

**Ejemplo:**

```markdown
![Foto del proyecto](/static/uploads/abc123.jpg){.center}

![Logo](/static/uploads/logo.jpg){.left}

Este texto fluye a la derecha de la imagen flotante.
```

Los posts se pueden guardar como **borrador** o **publicar** directamente desde el formulario.

También se pueden **programar**: elige día y hora en «Publicar más adelante» y pulsa **Programar**. La entrada sigue
oculta hasta entonces y se publica sola con esa fecha, sin tareas programadas en el servidor (se comprueba en cada
visita). Las horas son las de `SITE_TIMEZONE` (por defecto, `Europe/Madrid`). Programar no envía la entrada a los
destinos WordPress: eso se sigue haciendo desde «Enviar a…».

---

## Estructura del proyecto

```
publicablog/
├── app.py                  # Punto de entrada — factory create_app()
├── create_admin.py         # Script CLI para crear administradores
├── requirements.txt        # Dependencias Python
├── Dockerfile              # Imagen Alpine, Gunicorn, usuario no-root
├── .env                    # Variables de entorno locales (no subir a git)
├── .env.example            # Plantilla de variables de entorno
├── .dockerignore
├── run_flask.sh            # Arranca la imagen Docker en local (primer puerto libre desde 5003)
├── start.sh                # Atajo de run_flask.sh
│
├── config/
│   └── config.py           # Clases Config: Development, Production, Testing
│
├── models/
│   ├── user.py             # Cuentas: acceso, aprobación, avatar, recuperación de contraseña
│   ├── post.py             # Entradas: Markdown, slug, etiquetas, visitas, programación
│   ├── destination.py      # Sitios WordPress, con la contraseña cifrada
│   ├── post_send.py        # Envíos de cada entrada a cada destino
│   └── site_settings.py    # Ajustes del blog (nombre, textos)
│
├── views/
│   ├── main.py             # Blog público: listado, buscador, etiquetas, RSS, contacto
│   ├── auth.py             # Acceso, registro opcional, perfil, contraseña
│   ├── admin.py            # Entradas, usuarios, imágenes, exportación, IA en el editor
│   ├── blog_ai.py          # Ajustes del blog y «Crear blog con IA»
│   ├── destinations.py     # Alta y prueba de destinos WordPress
│   ├── sends.py            # «Enviar a…»
│   └── api.py              # API REST pública
│
├── utils/
│   ├── ai/                 # Proveedor de IA, borradores, asistente y plan del blog
│   ├── destinations/       # Cliente WordPress, cifrado y comprobación de direcciones
│   ├── mail.py             # Correos (contacto, invitación, aprobación, contraseña)
│   ├── post_search.py      # Buscador, etiquetas y entradas relacionadas
│   ├── scheduling.py       # Publicación programada
│   ├── image_helpers.py    # JPEG, WebP y AVIF de cada imagen
│   ├── wxr.py              # Exportación a WordPress
│   └── …                   # SEO, sitemap, RSS, límites de peticiones, logs, cabeceras
│
├── templates/              # Plantillas Jinja2: público, auth/, admin/, email/ y macros/
├── static/                 # CSS, JavaScript, iconos y uploads/ (imágenes subidas)
├── migrations/             # Migraciones Alembic
├── tests/                  # unit/, integration/, e2e/ (Playwright) y benchmarks/
└── landing/                # Página de publicablog.com, independiente de la aplicación
```

---

## API REST

Base URL: `http://localhost:5003/api`

| Método | Endpoint | Descripción | Auth |
|---|---|---|---|
| GET | `/api/status` | Estado de la aplicación | No |
| GET | `/api/posts` | Lista de posts publicados | No |
| GET | `/api/posts/<slug>` | Post individual con contenido | No |
| GET/POST | `/api/data` | Endpoint genérico de datos | No |

### Parámetros de `/api/posts`

| Parámetro | Tipo | Descripción |
|---|---|---|
| `page` | int | Número de página (default: 1) |
| `per_page` | int | Posts por página (default: 10) |
| `tag` | string | Filtrar por etiqueta |

### Ejemplo

```bash
# Listar posts publicados
curl http://localhost:5003/api/posts

# Filtrar por etiqueta
curl "http://localhost:5003/api/posts?tag=flask&page=1"

# Post individual
curl http://localhost:5003/api/posts/mi-primer-post
```

---

## Exportación a WordPress

Genera un fichero `.xml` en formato **WXR 1.2** compatible con el importador nativo de WordPress.

### Desde el panel

1. Inicia sesión como admin
2. Ve a **Exportar** en el menú superior (o botón **⬇ Exportar WP** en el dashboard)
3. Elige qué exportar: solo publicados / todos / solo borradores
4. Introduce la URL del WordPress de destino y el título del sitio
5. Pulsa **Descargar XML**

### Importar en WordPress

1. En WordPress: **Herramientas → Importar → WordPress**
2. Instala el plugin importador si te lo pide
3. Sube el fichero `.xml` descargado
4. Asigna los autores y sigue el asistente

### Qué incluye el XML

| Campo del blog | Campo WXR |
|---|---|
| Título | `<title>` |
| Contenido (Markdown → HTML) | `<content:encoded>` |
| Resumen | `<excerpt:encoded>` |
| Slug | `<wp:post_name>` |
| Estado (publicado/borrador) | `<wp:status>` publish / draft |
| Etiquetas | `<category domain="post_tag">` |
| Autor | `<dc:creator>` + `<wp:author>` |
| Fechas | `<wp:post_date>` |

---

## Docker

### Desarrollo con Docker

```bash
# Construir imagen
docker build -t flask-blog .

# Ejecutar con variables de entorno
# La imagen usa FLASK_ENV=production (cookies de sesión solo por HTTPS).
# En local por HTTP, sobrescríbelo con FLASK_ENV=development o no podrás iniciar sesión.
docker run -d \
  -p 5003:5000 \
  -e FLASK_ENV=development \
  -e SECRET_KEY=mi-clave-segura \
  -e DATABASE_URL=sqlite:///app.db \
  -e MAIL_USERNAME=tu@gmail.com \
  -e MAIL_PASSWORD=apppassword16chars \
  --name flask-blog \
  flask-blog

# Ver logs
docker logs -f flask-blog

# Parar y eliminar
docker stop flask-blog && docker rm flask-blog
```

### Imagen pública en Docker Hub

```bash
docker run -d -p 5003:5000 \
  -e SECRET_KEY=mi-clave-segura \
  -e ADMIN_SEED_PASSWORD=una-contraseña-segura \
  --name flask-blog edefrutos/publicablog:latest
```

> Sin `ADMIN_SEED_PASSWORD` no se crea ningún admin; créalo después con `docker exec -it flask-blog python create_admin.py`. Sirve el contenedor detrás de un proxy HTTPS: con `FLASK_ENV=production` las cookies de sesión solo viajan por HTTPS.

### Variables de entorno disponibles

| Variable | Valor por defecto | Descripción |
|---|---|---|
| `FLASK_ENV` | `development` (imagen Docker: `production`) | `development` \| `production` \| `testing`. Sin definir usa la config de desarrollo, pero no crea el admin con `admin123` |
| `ADMIN_SEED_PASSWORD` | — | Contraseña del admin por defecto fuera de `development`/`testing`; si falta, no se crea admin |
| `FLASK_DEBUG` | `False` | Activar modo debug |
| `SECRET_KEY` | *(inseguro)* | **Cambiar siempre en producción** |
| `DATABASE_URL` | `sqlite:///app.db` | URL de conexión a la base de datos |
| `HOST` | `0.0.0.0` | Interfaz de escucha (`python app.py`, `flask run --host`) |
| `PORT` | `5003` en `app.py` | Puerto con `python app.py` (fallback en código si no está en `.env`) |
| `FLASK_RUN_PORT` | `5000` (Flask CLI) | Puerto con `flask run`; **pon `5003` en `.env`** para alinearlo con el resto del proyecto |
| `MAIL_SERVER` | `smtp.gmail.com` | Servidor SMTP |
| `MAIL_PORT` | `587` | Puerto SMTP |
| `MAIL_USERNAME` | — | Cuenta de Gmail |
| `MAIL_PASSWORD` | — | App Password de Google |
| `MAIL_DEFAULT_SENDER` | = `MAIL_USERNAME` | Dirección remitente |
| `MAIL_USE_TLS` / `MAIL_USE_SSL` | `true` / `false` | Para SMTPS en el 465: `false` / `true` |
| `ADMIN_EMAIL` | = `MAIL_USERNAME` | Quién recibe el formulario de contacto |
| `SITE_URL` | `http://localhost:5003` | Dirección pública, sin barra final |
| `SITE_TIMEZONE` | `Europe/Madrid` | Hora de las fechas y de la publicación programada |
| `REGISTRATION_ENABLED` | `false` | Abre el registro público (con aprobación) |
| `TRUSTED_PROXY_HOPS` | `1` en producción, `0` en el resto | Proxies inversos de confianza delante de la aplicación |
| `JWT_SECRET_KEY` | *(inseguro)* | **Cambiar siempre en producción** |
| `DESTINATION_SECRET_KEY` | — | Cifra las contraseñas de los destinos; sin ella quedan desactivados |
| `DESTINATION_HTTP_TIMEOUT` | `10` | Segundos por petición a un destino |
| `ANTHROPIC_API_KEY` | — | Activa la IA |
| `AI_PROVIDER` | `anthropic` | `none` la desactiva |
| `AI_MODEL`, `AI_EFFORT` | `claude-opus-5-5`, `medium` | Modelo y esfuerzo |
| `AI_TIMEOUT`, `AI_MAX_RETRIES` | `120`, `2` | Segundos por intento y reintentos |
| `AI_FALLBACKS` | `true` | Reintenta en otro modelo si el principal rechaza |
| `AI_MAX_TOKENS_TEXT`, `AI_MAX_TOKENS_STRUCTURED` | `64000`, `16000` | Tamaño máximo de las respuestas |
| `AI_RATE_LIMIT_PER_HOUR` | `20` | Peticiones de IA por administrador y hora |
| `REDIS_URL` | — | Límites de peticiones compartidos entre procesos |
| `SENTRY_DSN`, `SENTRY_ENVIRONMENT` | — | Aviso de errores en Sentry |
| `LOG_LEVEL` | `INFO` | Detalle de los logs |

### Detalles de la imagen Docker

| Característica | Valor |
|---|---|
| Base | `python:3.11-alpine` |
| Servidor WSGI | Gunicorn (1 worker, 8 hilos, timeout 120s) |
| Puerto interno | 5000 |
| Puerto externo por defecto | 5003 |
| Usuario | `appuser` (no-root, UID 1001) |
| Health check | `GET /health` cada 30s |

---

## Solución de problemas

### La app no arranca — error de base de datos

Si ves `Can't locate revision identified by '...'`, la tabla `alembic_version` apunta a una revisión que ya no existe en `migrations/versions/`. Opciones:

```bash
source .venv/bin/activate
export FLASK_APP=app.py

# Si el schema ya coincide con los modelos actuales:
flask db stamp head

# Si necesitas recrear desde cero (¡pierdes datos!):
rm instance/app.db
flask db upgrade
python app.py
```

Para columnas nuevas en instalaciones muy antiguas sin migraciones, preferir `flask db migrate` + `flask db upgrade` en lugar de ALTER manual.

### Conflicto con DATABASE\_URL del sistema

Si tienes una variable `DATABASE_URL` definida globalmente en tu entorno (por ejemplo de Prisma u otro proyecto), el `.env` local la sobreescribe gracias a `load_dotenv(override=True)`. Asegúrate de que `.env` contiene:

```dotenv
DATABASE_URL=sqlite:///app.db
```

### El email no se envía

1. Verifica que `MAIL_USERNAME` y `MAIL_PASSWORD` están en `.env`
2. Comprueba que el App Password es correcto (16 caracteres, sin espacios)
3. Asegúrate de que la verificación en dos pasos está activa en tu cuenta Google
4. Revisa los logs del servidor para ver el error exacto

### Puerto de desarrollo (5003)

El proyecto usa **5003** como puerto local por defecto (documentación, `run_flask.sh`, mapeo Docker `-p 5003:5000`, enlaces en emails de reset, etc.).

| Comando | Variable que lee | Sin configurar escucha en… |
|---|---|---|
| `python app.py` | `PORT` (fallback `5003` en `app.py`) | 5003 |
| `flask run` | `FLASK_RUN_PORT` (no usa `PORT`) | **5000** |

Para evitar confusiones, define **ambas** en `.env`:

```dotenv
PORT=5003
FLASK_RUN_PORT=5003
```

En producción/Docker, Gunicorn suele escuchar en **5000** dentro del contenedor; el host publica **5003** (`-p 5003:5000`).

> En macOS el puerto **5000** del host lo ocupa el Receptor AirPlay (`ControlCenter`). No afecta al mapeo `-p 5003:5000`; solo chocaría con `-p 5000:5000`.

### Probar la imagen Docker en local

```bash
./run_flask.sh                    # imagen de Docker Hub (edefrutos/publicablog:latest)
IMAGE=flask-blog ./run_flask.sh   # imagen construida con: docker build -t flask-blog .
```

El script usa el primer puerto libre desde 5003, arranca con `FLASK_ENV=development` (en HTTP local las cookies `Secure` de producción impedirían iniciar sesión), guarda la base de datos en el volumen `edefrutos-blog-data` y espera a que `/health` responda. Acepta también `FLASK_ENV` y `SECRET_KEY`.

### Puerto 5003 ocupado

```bash
# Ver qué proceso usa el puerto
lsof -i :5003

# Cambiar el puerto en .env (actualiza las dos variables)
PORT=5004
FLASK_RUN_PORT=5004
```

### Permisos en los scripts de shell

```bash
chmod +x start.sh run_flask.sh
```

---

## Endpoints de sistema

```bash
# Estado de salud (para Docker health check y monitoreo)
curl http://localhost:5003/health

# Estado de la API
curl http://localhost:5003/api/status
```

`/metrics`, `/info` y `/health/email` requieren sesión de administrador: ábrelos en el navegador.

---

## Licencia

[MIT](LICENSE) — libre para uso personal y comercial, conservando el aviso de autoría.

La fuente de la página de presentación (`landing/schibsted-grotesk.woff2`) tiene su propia licencia: [SIL Open Font License 1.1](landing/OFL.txt).
