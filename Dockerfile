# Dockerfile para aplicación Flask
FROM python:3.11-alpine

# Variables de entorno
# FLASK_ENV=production: imagen pensada para servirse detrás de un proxy HTTPS
# (cookies de sesión Secure). Para usarla en local por HTTP: -e FLASK_ENV=development
ENV FLASK_ENV=production \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Crear usuario no-root para seguridad
RUN addgroup -g 1001 -S appgroup && \
    adduser -u 1001 -S appuser -G appgroup

# Establecer el directorio de trabajo
WORKDIR /app

# Instalar dependencias del sistema si son necesarias
RUN apk add --no-cache \
    gcc \
    musl-dev \
    && rm -rf /var/cache/apk/*

# Copiar y instalar dependencias de Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código de la aplicación
COPY --chown=appuser:appgroup . .

# instance/ (SQLite) se excluye en .dockerignore y /app pertenece a root:
# crearla con dueño appuser para que la app pueda escribir la base de datos
RUN mkdir -p /app/instance && chown appuser:appgroup /app/instance

# Cambiar al usuario no-root
USER appuser

# Exponer el puerto de Gunicorn (el mismo que usan --bind y HEALTHCHECK)
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

# Comando para producción con Gunicorn
# gthread: los borradores con IA se envían en streaming (SSE) durante minutos; con hilos
# no bloquean el worker y --timeout no los corta (vigila el proceso, no la petición).
# Un solo worker: los límites de peticiones se cuentan en memoria, por proceso. Para usar
# más workers, define REDIS_URL o el límite real se multiplicará por el número de workers.
# --preload: create_app() (migraciones y admin inicial) corre una vez en el maestro,
# no en cada worker a la vez (con la BD vacía chocaban al crear el admin).
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--worker-class", "gthread", "--threads", "8", "--timeout", "120", "--preload", "app:app"]

# Para desarrollo, descomenta la siguiente línea y comenta la anterior:
# CMD ["python", "app.py"]
