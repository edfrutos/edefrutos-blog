# Guía de despliegue en producción — Plesk / Ubuntu

**Entorno objetivo:**
- Servidor: Ubuntu/Debian con Plesk Obsidian
- Dominio: `blog.efjdefrutos.com`
- Base de datos: MariaDB
- Acceso: SSH como `root`
- Despliegue: SFTP (sin repositorio git en el servidor)

---

## Índice

1. [Preparar el servidor](#1-preparar-el-servidor)
2. [Crear el dominio en Plesk](#2-crear-el-dominio-en-plesk)
3. [Subir el código al servidor](#3-subir-el-código-al-servidor)
4. [Crear el entorno virtual y dependencias](#4-crear-el-entorno-virtual-y-dependencias)
5. [Crear la base de datos MariaDB](#5-crear-la-base-de-datos-mariadb)
6. [Configurar las variables de entorno](#6-configurar-las-variables-de-entorno)
7. [Inicializar la base de datos](#7-inicializar-la-base-de-datos)
8. [Configurar Gunicorn como servicio systemd](#8-configurar-gunicorn-como-servicio-systemd)
9. [Configurar Nginx en Plesk como proxy inverso](#9-configurar-nginx-en-plesk-como-proxy-inverso)
10. [Activar SSL con Let's Encrypt desde Plesk](#10-activar-ssl-con-lets-encrypt-desde-plesk)
11. [Verificación final](#11-verificación-final)
12. [Script de actualización](#12-script-de-actualización)
13. [Mantenimiento y operación](#13-mantenimiento-y-operación)
14. [Apéndice: PostgreSQL (alternativa)](#14-apéndice-postgresql-alternativa)
15. [Apéndice: Migración SQLite → PostgreSQL](#15-apéndice-migración-sqlite--postgresql)

---

## 1. Preparar el servidor

Conecta al servidor por SSH como root:

```bash
ssh root@<ip-del-servidor>
```

Actualiza el sistema e instala las dependencias del sistema operativo:

```bash
apt update && apt upgrade -y
apt install -y python3.11 python3.11-venv python3.11-dev \
               python3-pip build-essential \
               libmariadb-dev pkg-config \
               curl git
```

> **Nota:** `libmariadb-dev` es necesario para compilar el conector Python de MariaDB (`PyMySQL` no lo necesita, pero `mysqlclient` sí). En esta guía usaremos `PyMySQL` que es puro Python y no requiere compilación.

Verifica la versión de Python:

```bash
python3.11 --version
# Python 3.11.x
```

---

## 2. Crear el dominio en Plesk

1. Entra en el panel de Plesk: `https://<ip-del-servidor>:8443`
2. Ve a **Sitios web y dominios → Añadir dominio**
3. Introduce: `blog.efjdefrutos.com`
4. En **Tipo de alojamiento** selecciona **Sin alojamiento** (lo gestionaremos manualmente con Nginx)
5. Anota la ruta del directorio raíz que Plesk asigna, normalmente:
   ```
   /var/www/vhosts/blog.efjdefrutos.com/httpdocs/
   ```

Crea la estructura de directorios del proyecto:

```bash
mkdir -p /var/www/vhosts/blog.efjdefrutos.com/flask-blog
mkdir -p /var/www/vhosts/blog.efjdefrutos.com/flask-blog/instance
```

---

## 3. Subir el código al servidor

Desde tu **Mac local**, empaqueta el proyecto excluyendo lo innecesario:

```bash
cd /Users/edefrutos/edefrutos-blog

tar --exclude='.venv' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.git' \
    --exclude='instance' \
    --exclude='.env' \
    --exclude='*.db' \
    -czf flask-blog.tar.gz .
```

Sube el paquete al servidor con `scp`:

```bash
scp flask-blog.tar.gz root@<ip-del-servidor>:/var/www/vhosts/blog.efjdefrutos.com/
```

En el servidor, descomprime:

```bash
cd /var/www/vhosts/blog.efjdefrutos.com/flask-blog
tar -xzf ../flask-blog.tar.gz
rm ../flask-blog.tar.gz
```

Verifica la estructura:

```bash
ls -la /var/www/vhosts/blog.efjdefrutos.com/flask-blog/
# Debe mostrar: app.py, requirements.txt, config/, models/, views/, templates/, etc.
```

---

## 4. Crear el entorno virtual y dependencias

```bash
cd /var/www/vhosts/blog.efjdefrutos.com/flask-blog

# Crear entorno virtual con Python 3.11
python3.11 -m venv .venv

# Activar
source .venv/bin/activate

# Actualizar pip
pip install --upgrade pip

# Instalar dependencias del proyecto
pip install -r requirements.txt

# Instalar conector MariaDB (PyMySQL — puro Python, sin compilación)
pip install PyMySQL cryptography
```

Verifica que Flask arranca (sin DB aún):

```bash
python -c "import flask; print(flask.__version__)"
# 2.x.x
```

---

## 5. Crear la base de datos MariaDB

### Desde Plesk (recomendado)

1. En Plesk: **Bases de datos → Añadir base de datos**
2. Rellena:
   - **Nombre de la BD**: `flaskblog`
   - **Usuario**: `flaskblog_user`
   - **Contraseña**: genera una segura (guárdala, la necesitarás en el `.env`)
3. Pulsa **Aceptar**

### Desde la línea de comandos (alternativa)

```bash
mysql -u root -p
```

```sql
CREATE DATABASE flaskblog CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'flaskblog_user'@'localhost' IDENTIFIED BY 'TU_PASSWORD_SEGURA';
GRANT ALL PRIVILEGES ON flaskblog.* TO 'flaskblog_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

Verifica la conexión:

```bash
mysql -u flaskblog_user -p flaskblog -e "SELECT 1;"
# Debe devolver: 1
```

---

## 6. Configurar las variables de entorno

Crea el fichero `.env` de producción:

```bash
nano /var/www/vhosts/blog.efjdefrutos.com/flask-blog/.env
```

Contenido (ajusta los valores marcados con `<...>`):

```dotenv
# Entorno
FLASK_ENV=production
FLASK_DEBUG=False

# Seguridad — genera con: python3 -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY=<pega-aqui-tu-clave-de-64-caracteres>
JWT_SECRET_KEY=<pega-aqui-otra-clave-diferente>

# Base de datos MariaDB
# PyMySQL como driver: mysql+pymysql://
DATABASE_URL=mysql+pymysql://flaskblog_user:TU_PASSWORD_SEGURA@localhost/flaskblog?charset=utf8mb4

# Servidor
HOST=127.0.0.1
PORT=5000

# Email (Gmail App Password)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=tu_cuenta@gmail.com
MAIL_PASSWORD=abcdefghijklmnop
MAIL_DEFAULT_SENDER=tu_cuenta@gmail.com
ADMIN_EMAIL=tu_cuenta@gmail.com

# URL pública del sitio (sin barra final) — obligatoria en producción para meta OG/Twitter
SITE_URL=https://blog.efjdefrutos.com

# IA (opcional). Sin clave, o con AI_PROVIDER=none, el blog funciona igual
# y las acciones de IA aparecen desactivadas.
# ANTHROPIC_API_KEY=<clave de https://platform.claude.com>
# AI_PROVIDER=anthropic
# AI_MODEL=claude-opus-5-5
# AI_EFFORT=medium

# Registro público de cuentas. Cerrado si no se define: solo entran las cuentas
# que crea o invita un administrador.
# REGISTRATION_ENABLED=true

# Destinos externos (WordPress). Sin clave, quedan desactivados.
# DESTINATION_SECRET_KEY=<generada abajo>
```

**IA:** la clave vive solo en este `.env` (permisos `600`), nunca en el repositorio ni en
los logs. Variables opcionales: `AI_TIMEOUT` (segundos por intento, 120), `AI_MAX_RETRIES` (2),
`AI_FALLBACKS` (`true`: si el modelo rechaza, el servidor reintenta en otro modelo),
`AI_MAX_TOKENS_TEXT` (64000), `AI_MAX_TOKENS_STRUCTURED` (16000) y
`AI_RATE_LIMIT_PER_HOUR` (20 peticiones de IA por administrador y hora). Un valor no válido
desactiva la IA con un aviso en el log; nunca impide arrancar. Para comprobarlo, abre
`/health` en el navegador con sesión de administrador (sin ella solo salen estado, BD y
versión): muestra `ai.configured` y, si está desactivada, `ai.reason` (`missing_key`, `disabled`,
`invalid_effort`…). Cada llamada deja un evento `ai.call` en el log con modelo, tokens,
duración y `request_id`, sin el texto de la petición ni de la respuesta.

Genera las claves seguras directamente en el servidor:

```bash
source .venv/bin/activate
python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))"
python3 -c "import secrets; print('JWT_SECRET_KEY=' + secrets.token_hex(32))"
python3 -c "from cryptography.fernet import Fernet; print('DESTINATION_SECRET_KEY=' + Fernet.generate_key().decode())"
```

**Destinos:** `DESTINATION_SECRET_KEY` cifra las contraseñas de aplicación de los sitios
WordPress (Admin → Destinos). Guárdala con el resto de secretos: si se pierde o se cambia,
las contraseñas guardadas dejan de poder leerse y hay que volver a introducirlas en cada
destino. Las peticiones salientes solo van a `https://` en el puerto 443, a IPs públicas, sin
seguir redirecciones y con un timeout de `DESTINATION_HTTP_TIMEOUT` segundos (10). `/health`,
con sesión de administrador, muestra `destinations.configured`. Al enviar una entrada (Editar → «Enviar a…»), el HTML
lleva las imágenes y enlaces internos con URL absoluta a `SITE_URL`, así que el blog debe ser
público y `SITE_URL` correcto.

Protege el fichero `.env` (solo lecible por root):

```bash
chmod 600 /var/www/vhosts/blog.efjdefrutos.com/flask-blog/.env
```

---

## 7. Inicializar la base de datos

Con el `.env` configurado, aplica las migraciones Alembic y crea el usuario admin inicial:

```bash
cd /var/www/vhosts/blog.efjdefrutos.com/flask-blog
source .venv/bin/activate
export FLASK_APP=app.py

# Aplicar schema versionado
flask db upgrade
```

El arranque de Gunicorn (`create_app('production')`) también ejecuta `flask db upgrade` automáticamente; el comando anterior es idempotente y recomendado en el script de despliegue.

Verifica que las tablas se crearon en MariaDB:

```bash
mysql -u flaskblog_user -p flaskblog -e "SHOW TABLES;"
# users, posts, alembic_version
```

### Instalación existente (brownfield)

Si la base de datos ya tenía tablas creadas con `db.create_all()` u otro método anterior al baseline de migraciones:

1. Haz **backup** de la base de datos.
2. Comprueba que el schema coincide con los modelos actuales (`users`, `posts` y columnas del baseline).
3. Marca la revisión actual sin re-ejecutar DDL:

```bash
export FLASK_APP=app.py
flask db stamp head
flask db upgrade   # solo migraciones futuras
```

> Si el schema difiere del baseline, genera una migración incremental con `flask db migrate -m "descripción"` antes de `upgrade`.

### Volver de 2.14.0 o 2.13.0 a 2.12.0

Ninguna de las dos cambia la base de datos: basta con volver a la imagen anterior. Antes de la 2.14.0 el registro
público está siempre abierto.

### Volver de 2.12.0 a 2.11.0

2.12.0 añade la columna `posts.scheduled_at` (publicación programada). La 2.11.0 no conoce esa
migración y **no arranca** con la base de datos ya actualizada. Deshazla con el contenedor 2.12.0
todavía en marcha y cambia de imagen justo después (si la 2.12.0 se reinicia, la vuelve a aplicar):

```bash
flask --app app db downgrade l52publicablog01
```

No se pierden entradas; las que estuvieran programadas se quedan como borradores.

### Volver de 2.11.0 a 2.10.0

2.11.0 cambia el nombre de la aplicación a PublicaBlog y guarda en «Ajustes del blog» los textos que
tu blog ya mostraba. La 2.10.0 no conoce esa migración y **no arranca** con la base de datos ya
actualizada. Deshazla con el contenedor 2.11.0 todavía en marcha y cambia de imagen justo después:

```bash
flask --app app db downgrade k51sendsync01
```

No se pierde nada: el nombre y la descripción guardados se quedan.

### Volver de 2.10.0 a 2.9.0

2.10.0 añade dos columnas (`post_sends.content_hash` y `destinations.omit_repeated_image`). La 2.9.0
no conoce esa migración y **no arranca** con la base de datos ya actualizada. Deshazla con el
contenedor 2.10.0 todavía en marcha y cambia de imagen justo después (si la 2.10.0 se reinicia, la
vuelve a aplicar):

```bash
flask --app app db downgrade j49sitesettings01
```

No se pierden entradas, destinos ni envíos; solo las huellas y la casilla recordada.

### Volver de 2.3.0 a 2.2.0

2.3.0 añade la tabla `site_settings`. La 2.2.0 no conoce esa migración y **no arranca** con la base
de datos ya actualizada. Deshazla con el contenedor 2.3.0 todavía en marcha y cambia de imagen justo
después (si la 2.3.0 se reinicia, la vuelve a aplicar):

```bash
flask --app app db downgrade i47postsends01
```

Se pierden el nombre, la descripción y la presentación guardados en «Ajustes del blog»; las entradas no.

Cambia la contraseña del admin por defecto:

```bash
python3 create_admin.py
# Sigue el asistente interactivo para crear tu admin de producción
```

> En producción (o con `FLASK_ENV` sin definir) el usuario `admin` por defecto **solo** se crea en el primer arranque si defines `ADMIN_SEED_PASSWORD` en `.env`; nunca usa `admin123`, que queda reservado a `FLASK_ENV=development`/`testing` explícito. Si no defines la variable, no se crea ningún admin: el log de arranque lo indica con el evento `admin_seed_skipped` (sin ninguna contraseña) y debes crear tu admin con `create_admin.py`, como arriba.

---

## 8. Configurar Gunicorn como servicio systemd

Crea el fichero de servicio:

```bash
nano /etc/systemd/system/flask-blog.service
```

Contenido:

```ini
[Unit]
Description=PublicaBlog — Gunicorn
After=network.target mariadb.service
Wants=mariadb.service

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/var/www/vhosts/blog.efjdefrutos.com/flask-blog
EnvironmentFile=/var/www/vhosts/blog.efjdefrutos.com/flask-blog/.env
ExecStart=/var/www/vhosts/blog.efjdefrutos.com/flask-blog/.venv/bin/gunicorn \
    --workers 1 \
    --worker-class gthread \
    --threads 8 \
    --bind 127.0.0.1:5000 \
    --timeout 120 \
    --access-logfile /var/log/flask-blog/access.log \
    --error-logfile /var/log/flask-blog/error.log \
    --log-level info \
    "app:create_app('production')"
ExecReload=/bin/kill -s HUP $MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Crea el directorio de logs y ajusta permisos:

```bash
mkdir -p /var/log/flask-blog
chown www-data:www-data /var/log/flask-blog

# Dar permisos a www-data sobre el directorio del proyecto
chown -R www-data:www-data /var/www/vhosts/blog.efjdefrutos.com/flask-blog
chmod -R 755 /var/www/vhosts/blog.efjdefrutos.com/flask-blog
chmod 600 /var/www/vhosts/blog.efjdefrutos.com/flask-blog/.env

# Directorios de uploads — deben ser escribibles por www-data (Gunicorn)
mkdir -p /var/www/vhosts/blog.efjdefrutos.com/flask-blog/static/uploads/avatars
mkdir -p /var/www/vhosts/blog.efjdefrutos.com/flask-blog/static/uploads
chown -R www-data:www-data /var/www/vhosts/blog.efjdefrutos.com/flask-blog/static/uploads
chmod -R 775 /var/www/vhosts/blog.efjdefrutos.com/flask-blog/static/uploads
```

> **Importante:** si `static/uploads/` no es escribible por `www-data`, la subida de imágenes (avatares y fotos en posts) fallará silenciosamente.

Activa e inicia el servicio:

```bash
systemctl daemon-reload
systemctl enable flask-blog
systemctl start flask-blog
systemctl status flask-blog
```

Deberías ver `Active: active (running)`. Verifica que Gunicorn escucha:

```bash
curl -s http://127.0.0.1:5000/health | python3 -m json.tool
# {"status": "healthy", "database": "healthy", ...}
```

---

## 9. Configurar Nginx en Plesk como proxy inverso

### Desde el panel de Plesk

1. Ve a **blog.efjdefrutos.com → Configuración de Apache y Nginx**
2. En la sección **Directivas adicionales de Nginx**, pega:

```nginx
location /static/ {
    alias /var/www/vhosts/blog.efjdefrutos.com/flask-blog/static/;
    expires 30d;
    add_header Cache-Control "public, immutable";
    access_log off;
}

location / {
    proxy_pass http://127.0.0.1:5000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_connect_timeout 60s;
    proxy_send_timeout 120s;
    proxy_read_timeout 300s;
    proxy_buffering on;
    proxy_buffer_size 8k;
    proxy_buffers 8 8k;
    client_max_body_size 16M;
}
```

3. Pulsa **Aceptar** — Plesk recargará Nginx automáticamente.

**Borradores con IA (streaming):** la generación llega al navegador como Server-Sent Events.
No hace falta desactivar `proxy_buffering`: Flask envía `X-Accel-Buffering: no` en esa
respuesta y Nginx la reenvía sin almacenarla. `proxy_read_timeout` cuenta el silencio
entre dos envíos, y el modelo puede pensar un rato antes de escribir la primera palabra;
por eso se sube a 300 s. Gunicorn usa `--worker-class gthread --threads 8` (§8): con
`sync`, cada generación bloquearía un worker entero y `--timeout` la cortaría.

### Verificar que Nginx redirige correctamente

```bash
curl -s http://blog.efjdefrutos.com/health
# {"status": "healthy", ...}
```

---

## 10. Activar SSL con Let's Encrypt desde Plesk

1. En Plesk: **blog.efjdefrutos.com → Certificados SSL/TLS**
2. Pulsa **Obtener gratis → Let's Encrypt**
3. Marca:
   - ✅ `blog.efjdefrutos.com`
   - ✅ Redirigir de HTTP a HTTPS
4. Introduce tu email de contacto
5. Pulsa **Obtener gratis**

Plesk gestiona la renovación automática cada 90 días.

Verifica HTTPS:

```bash
curl -s https://blog.efjdefrutos.com/health
# {"status": "healthy", ...}
```

> **Importante:** Una vez activo HTTPS, la configuración de producción activa `SESSION_COOKIE_SECURE=True` automáticamente (ya está en `ProductionConfig`). Las cookies de sesión solo se enviarán por HTTPS.

---

## 11. Verificación final

Ejecuta estas comprobaciones desde el servidor:

```bash
# 1. Servicio activo
systemctl is-active flask-blog
# active

# 2. Health check interno
curl -s http://127.0.0.1:5000/health | python3 -m json.tool

# 3. Health check externo (HTTPS)
curl -s https://blog.efjdefrutos.com/health | python3 -m json.tool

# 4. API pública
curl -s https://blog.efjdefrutos.com/api/status | python3 -m json.tool

# 5. Logs de Gunicorn
tail -f /var/log/flask-blog/error.log

# 6. Logs del servicio systemd
journalctl -u flask-blog -f
```

Lista de comprobación:

- [ ] `https://blog.efjdefrutos.com` carga el blog
- [ ] `https://blog.efjdefrutos.com/auth/login` muestra el formulario de login
- [ ] Login con el admin funciona
- [ ] Panel de admin accesible en `/admin/`
- [ ] `/health` devuelve `"database": "healthy"`
- [ ] Certificado SSL válido (candado verde en el navegador)
- [ ] HTTP redirige automáticamente a HTTPS

---

## 12. Script de actualización

Cuando necesites subir una nueva versión del código, usa este flujo:

### En tu Mac local — empaquetar

```bash
cd /Users/edefrutos/edefrutos-blog

tar --exclude='.venv' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.git' \
    --exclude='instance' \
    --exclude='.env' \
    --exclude='*.db' \
    -czf flask-blog-update.tar.gz .

scp flask-blog-update.tar.gz root@<ip-del-servidor>:/tmp/
```

### En el servidor — script de actualización

Crea el script una sola vez:

```bash
nano /usr/local/bin/update-flask-blog.sh
```

Contenido:

```bash
#!/bin/bash
set -e

APP_DIR="/var/www/vhosts/blog.efjdefrutos.com/flask-blog"
PACKAGE="/tmp/flask-blog-update.tar.gz"
LOG="/var/log/flask-blog/deploy.log"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Iniciando actualización..." | tee -a "$LOG"

# Verificar que el paquete existe
if [ ! -f "$PACKAGE" ]; then
    echo "ERROR: No se encontró $PACKAGE" | tee -a "$LOG"
    exit 1
fi

# Parar el servicio
echo "Parando flask-blog..." | tee -a "$LOG"
systemctl stop flask-blog

# Backup del .env (por seguridad)
cp "$APP_DIR/.env" /tmp/.env.backup

# Descomprimir (sobreescribe el código, respeta instance/ y .env)
echo "Desplegando código..." | tee -a "$LOG"
tar -xzf "$PACKAGE" -C "$APP_DIR" \
    --exclude='.env' \
    --exclude='instance'

# Restaurar .env si se sobreescribió
cp /tmp/.env.backup "$APP_DIR/.env"
chmod 600 "$APP_DIR/.env"

# Actualizar dependencias
echo "Actualizando dependencias..." | tee -a "$LOG"
source "$APP_DIR/.venv/bin/activate"
pip install -r "$APP_DIR/requirements.txt" --quiet

# Ajustar permisos
chown -R www-data:www-data "$APP_DIR"
chmod 600 "$APP_DIR/.env"

# Reiniciar servicio
echo "Reiniciando flask-blog..." | tee -a "$LOG"
systemctl start flask-blog
sleep 2

# Verificar que arrancó
if systemctl is-active --quiet flask-blog; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ✅ Actualización completada OK" | tee -a "$LOG"
    curl -s http://127.0.0.1:5000/health | python3 -m json.tool
else
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ❌ ERROR: el servicio no arrancó" | tee -a "$LOG"
    journalctl -u flask-blog --no-pager -n 20
    exit 1
fi

# Limpiar paquete
rm -f "$PACKAGE"
```

Dale permisos de ejecución:

```bash
chmod +x /usr/local/bin/update-flask-blog.sh
```

### Flujo completo de actualización

```bash
# 1. En tu Mac: empaquetar y subir
tar --exclude='.venv' --exclude='__pycache__' --exclude='*.pyc' \
    --exclude='.git' --exclude='instance' --exclude='.env' --exclude='*.db' \
    -czf flask-blog-update.tar.gz . && \
scp flask-blog-update.tar.gz root@<ip-del-servidor>:/tmp/

# 2. En el servidor: ejecutar el script
ssh root@<ip-del-servidor> "update-flask-blog.sh"
```

---

## 13. Mantenimiento y operación

### Comandos habituales

```bash
# Estado del servicio
systemctl status flask-blog

# Reiniciar (tras cambios de configuración)
systemctl restart flask-blog

# Recargar sin downtime (solo recarga workers)
systemctl reload flask-blog

# Ver logs en tiempo real
journalctl -u flask-blog -f

# Ver últimas 50 líneas de log de acceso
tail -50 /var/log/flask-blog/access.log

# Ver errores recientes
tail -50 /var/log/flask-blog/error.log
```

### Backup de la base de datos

```bash
# Backup manual
mysqldump -u flaskblog_user -p flaskblog > /root/backups/flaskblog_$(date +%Y%m%d).sql

# Restaurar
mysql -u flaskblog_user -p flaskblog < /root/backups/flaskblog_20260517.sql
```

Automatizar con cron (backup diario a las 3:00):

```bash
crontab -e
```

```cron
0 3 * * * mysqldump -u flaskblog_user -pTU_PASSWORD flaskblog > /root/backups/flaskblog_$(date +\%Y\%m\%d).sql 2>/dev/null
```

### Rotación de logs

```bash
nano /etc/logrotate.d/flask-blog
```

```
/var/log/flask-blog/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    postrotate
        systemctl reload flask-blog > /dev/null 2>&1 || true
    endscript
}
```

### Monitoreo del health check desde Plesk

Plesk permite configurar alertas de disponibilidad:

1. **Extensiones → Watchdog** (si está instalado)
2. O usa el endpoint `/health` con cualquier monitor externo (UptimeRobot, etc.):
   - URL: `https://blog.efjdefrutos.com/health`
   - Método: GET
   - Texto esperado: `"healthy"`
   - Intervalo: 5 minutos

---

## 14. Apéndice: PostgreSQL (alternativa)

La instalación actual en Plesk usa **MariaDB** (secciones 5–7). PostgreSQL 16 es un backend alternativo validado en CI (`/.github/workflows/postgresql.yml`).

### Dependencia

`psycopg[binary]` ya está en `requirements.txt`. Tras `pip install -r requirements.txt` no hace falta compilar drivers nativos.

### Crear base de datos y usuario

En el servidor PostgreSQL:

```bash
sudo -u postgres psql <<'SQL'
CREATE USER flaskblog_user WITH PASSWORD 'TU_PASSWORD_SEGURA';
CREATE DATABASE flaskblog OWNER flaskblog_user;
GRANT ALL PRIVILEGES ON DATABASE flaskblog TO flaskblog_user;
SQL
```

### Variables de entorno

En `.env`:

```dotenv
DATABASE_URL=postgresql+psycopg://flaskblog_user:TU_PASSWORD_SEGURA@localhost:5432/flaskblog
```

> SQLAlchemy acepta `postgresql://`; el driver explícito `postgresql+psycopg://` evita ambigüedad con psycopg3.

### Inicializar schema

Igual que MariaDB (sección 7):

```bash
export FLASK_APP=app.py
flask db upgrade
python3 create_admin.py   # opcional si quieres admin distinto al seed
```

Verifica tablas:

```bash
psql -U flaskblog_user -d flaskblog -c "\dt"
# users, posts, alembic_version
```

### systemd con PostgreSQL

En `flask-blog.service`, cambia la dependencia:

```ini
After=network.target postgresql.service
Wants=postgresql.service
```

---

## 15. Apéndice: Migración SQLite → PostgreSQL

Para mover datos de desarrollo (`instance/app.db`) o un despliegue SQLite a PostgreSQL:

### 1. Backup

```bash
cp instance/app.db instance/app.db.bak.$(date +%Y%m%d)
pg_dump -U flaskblog_user flaskblog > /root/backups/flaskblog_pg_$(date +%Y%m%d).sql 2>/dev/null || true
```

### 2. Schema en PostgreSQL

Configura `DATABASE_URL` apuntando a una base **vacía** y aplica migraciones:

```bash
export FLASK_APP=app.py
export DATABASE_URL=postgresql+psycopg://flaskblog_user:PASSWORD@localhost:5432/flaskblog
flask db upgrade
```

### 3. Exportar datos desde SQLite

Opción A — **pgloader** (recomendado para volúmenes medianos):

```bash
# Instalar pgloader (apt install pgloader)
pgloader sqlite:///ruta/a/instance/app.db postgresql://flaskblog_user:PASSWORD@localhost/flaskblog
```

Opción B — **export manual** (tablas pequeñas):

```bash
sqlite3 instance/app.db .dump > /tmp/flaskblog_sqlite.sql
# Revisar y adaptar tipos incompatible (BOOLEAN, DATETIME) antes de importar en psql
psql -U flaskblog_user -d flaskblog -f /tmp/flaskblog_sqlite_adapted.sql
```

### 4. Marcar revisión Alembic (brownfield)

Si importaste un schema que ya coincide con el baseline:

```bash
flask db stamp head
flask db upgrade   # solo migraciones futuras
```

### 5. Verificación

```bash
curl -s http://127.0.0.1:5000/health | python3 -m json.tool
# "database": "healthy"
```

---

## Resumen de rutas importantes

| Elemento | Ruta |
|---|---|
| Código de la app | `/var/www/vhosts/blog.efjdefrutos.com/flask-blog/` |
| Variables de entorno | `/var/www/vhosts/blog.efjdefrutos.com/flask-blog/.env` |
| Base de datos SQLite (si aplica) | `/var/www/vhosts/blog.efjdefrutos.com/flask-blog/instance/app.db` |
| Entorno virtual Python | `/var/www/vhosts/blog.efjdefrutos.com/flask-blog/.venv/` |
| Imágenes subidas (posts) | `/var/www/vhosts/blog.efjdefrutos.com/flask-blog/static/uploads/` |
| Avatares de usuario | `/var/www/vhosts/blog.efjdefrutos.com/flask-blog/static/uploads/avatars/` |
| Logs de Gunicorn | `/var/log/flask-blog/` |
| Servicio systemd | `/etc/systemd/system/flask-blog.service` |
| Script de actualización | `/usr/local/bin/update-flask-blog.sh` |
| Logs de rotación | `/etc/logrotate.d/flask-blog` |

---

*Guía generada para PublicaBlog (entonces edefrutos-blog) v2.1.0 — mayo 2026*
