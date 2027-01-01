# PublicaBlog — Guía rápida

> Escribe una vez, publica en tu blog y envíalo a tus otros sitios.

Blog personal con gestor de contenidos: las entradas se escriben en **Markdown**, se publican desde un panel de administración y solo entran las cuentas que crea, invita o aprueba un administrador. Leer el blog no requiere cuenta.

Esta guía sirve para ponerlo en marcha en pocos minutos. La documentación completa (configuración, tests, API, estructura del código) está en **[PublicaBlog.md](PublicaBlog.md)** y el despliegue en servidor en **[DEPLOY.md](DEPLOY.md)**.

## Qué incluye

- Blog público con paginación, buscador, páginas por etiqueta, entradas relacionadas, RSS, contador de visitas, sitemap y formulario de contacto
- Editor Markdown (EasyMDE) con vista previa y subida de imágenes
- Panel de administración de entradas y usuarios
- Cuentas por invitación; registro público opcional (`REGISTRATION_ENABLED=true`), con aprobación y avisos por email
- Recuperación de contraseña por email
- Perfil de usuario con foto de avatar
- Publicación programada
- Envío de entradas a tus sitios WordPress y exportación completa (WXR)
- Asistente de IA opcional, desactivado sin clave
- API REST de solo lectura para las entradas publicadas

## Opción 1 — Probarlo con Docker (lo más rápido)

Solo necesitas **Docker** instalado.

```bash
git clone https://github.com/edfrutos/publicablog
cd publicablog
./run_flask.sh
```

El script descarga la imagen `edefrutos/publicablog:latest`, la arranca en el primer puerto libre desde el **5003** y espera a que responda. Al terminar muestra la dirección, normalmente `http://localhost:5003`.

Entra con el usuario **`admin`** y la contraseña **`admin123`**. Ese usuario solo se crea así porque el script arranca en modo `development`; no lo uses en un servidor público.

Para probar el código que tienes en local en lugar de la imagen publicada:

```bash
docker build -t flask-blog .
IMAGE=flask-blog ./run_flask.sh
```

Los datos se guardan en el volumen Docker `edefrutos-blog-data` (conserva el nombre anterior de la aplicación) y se conservan entre reinicios.

| Acción | Comando |
|---|---|
| Ver los logs | `docker logs -f edefrutos-blog` |
| Parar | `docker stop edefrutos-blog` |
| Volver a arrancar | `./run_flask.sh` |
| Borrar todo y empezar de cero | `docker rm -f edefrutos-blog && docker volume rm edefrutos-blog-data` |

## Opción 2 — Ejecutarlo con Python

Necesitas **Python 3.11 o superior**.

```bash
git clone https://github.com/edfrutos/publicablog
cd publicablog
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # revisa los valores, sobre todo SECRET_KEY
python app.py
```

Abre `http://localhost:5003`. Con `FLASK_ENV=development` (el valor de `.env.example`) se crea el usuario `admin` / `admin123`. La base de datos SQLite queda en `instance/app.db`.

## Primeros pasos

1. Entra en `/auth/login` con el administrador.
2. Cambia su contraseña en **`/auth/profile`**.
3. Crea una entrada desde **`/admin/post/new`** y pulsa **Publicar**: aparecerá en **`/blog`**. Para que se publique sola otro día, elige fecha y hora y pulsa **Programar**.
4. Para crear otro administrador: `python create_admin.py` (o, con Docker, `docker exec -it edefrutos-blog python create_admin.py`).

Para que funcionen los emails (aprobación de usuarios, recuperación de contraseña, contacto) configura `MAIL_USERNAME`, `MAIL_PASSWORD` y `MAIL_DEFAULT_SENDER` en `.env`. Con Gmail hace falta una *contraseña de aplicación*; los pasos están en [PublicaBlog.md](PublicaBlog.md#3-configurar-email-con-gmail-app-password).

## Direcciones útiles

| Dirección | Qué es |
|---|---|
| `/blog` | Entradas publicadas |
| `/admin/` | Panel de administración |
| `/admin/users` | Invitar, aprobar y editar usuarios |
| `/admin/destinations` | Sitios WordPress a los que enviar entradas |
| `/admin/export` | Exportar a WordPress |
| `/auth/register` | Registro, si está abierto (queda pendiente de aprobación) |
| `/contacto` | Formulario de contacto |
| `/health` | Comprobación de que la aplicación responde |
| `/api/posts` | Entradas publicadas en JSON |

## En producción

En un servidor, la imagen Docker arranca con `FLASK_ENV=production`:

- **No** se crea `admin`/`admin123`. Define `ADMIN_SEED_PASSWORD` para crear el administrador en el primer arranque, o créalo después con `create_admin.py`.
- Las cookies de sesión solo viajan por **HTTPS**: sirve la aplicación detrás de un proxy con certificado (Nginx, Plesk…).
- Define una `SECRET_KEY` propia y fija.

```bash
docker run -d --name edefrutos-blog -p 5003:5000 \
  -e SECRET_KEY='una-clave-larga-y-aleatoria' \
  -e ADMIN_SEED_PASSWORD='una-contraseña-segura' \
  -v edefrutos-blog-data:/app/instance \
  edefrutos/publicablog:latest
```

La instalación sin Docker (Plesk + Ubuntu, Gunicorn y Nginx) está en [DEPLOY.md](DEPLOY.md).

## Problemas frecuentes

**No puedo iniciar sesión en `http://localhost` con la imagen Docker.**
La imagen trae `FLASK_ENV=production` y la cookie de sesión exige HTTPS. Arranca con `./run_flask.sh`, que ya usa `development`, o añade `-e FLASK_ENV=development` a tu `docker run`.

**No aparece ningún usuario `admin`.**
Fuera de `development` solo se crea si defines `ADMIN_SEED_PASSWORD`. El log lo indica con `admin_seed_skipped`. Crea uno con `create_admin.py`.

**`http://localhost:5003` no responde.**
```bash
docker ps -a --filter name=edefrutos-blog --format '{{.Status}} {{.Ports}}'
docker logs --tail 40 edefrutos-blog
```
Si el puerto 5003 estaba ocupado, el script habrá usado el siguiente libre (5004, 5005…): mira la columna de puertos.

**El puerto 5000 está ocupado en el Mac.**
Es el Receptor AirPlay de macOS (`ControlCenter`). No afecta: el blog se publica en el 5003 del Mac; el 5000 es el puerto interno del contenedor.

**Los scripts no se ejecutan (`Permission denied`).**
```bash
chmod +x run_flask.sh start.sh
```

## Licencia

[MIT](LICENSE).
