#!/bin/bash
# Arranca la imagen Docker del blog en local, en el primer puerto libre desde 5003.
#
# Variables opcionales:
#   IMAGE      imagen a ejecutar (por defecto la publicada en Docker Hub;
#              usa IMAGE=flask-blog para una construida con `docker build -t flask-blog .`)
#   FLASK_ENV  por defecto development: la imagen trae production, cuyas cookies
#              de sesión solo viajan por HTTPS y en http://localhost no podrías iniciar sesión.
#   SECRET_KEY clave de sesión; si no la defines se usa la de desarrollo.
#   ANTHROPIC_API_KEY, AI_PROVIDER, AI_MODEL, AI_EFFORT  activan la IA en el contenedor.
#
# Los datos (SQLite en /app/instance) se guardan en el volumen edefrutos-blog-data,
# así que sobreviven a cada reinicio del contenedor. Conserva el nombre anterior de la
# aplicación a propósito: con otro, las instalaciones existentes arrancarían vacías.

set -euo pipefail

IMAGE="${IMAGE:-edefrutos/edefrutos-blog:latest}"
CONTAINER=edefrutos-blog
VOLUME=edefrutos-blog-data
FLASK_ENV="${FLASK_ENV:-development}"

find_available_port() {
    local port=$1
    while lsof -Pi :"$port" -sTCP:LISTEN -t >/dev/null 2>&1; do
        echo "Puerto $port ocupado, probando $((port + 1))" >&2
        port=$((port + 1))
    done
    echo "$port"
}

PORT=$(find_available_port 5003)

echo "🚀 Iniciando $IMAGE en el puerto $PORT (FLASK_ENV=$FLASK_ENV)"

docker rm -f "$CONTAINER" >/dev/null 2>&1 || true

run_args=(-d -p "$PORT:5000" --name "$CONTAINER"
          -v "$VOLUME:/app/instance"
          -e FLASK_ENV="$FLASK_ENV")
if [ -n "${SECRET_KEY:-}" ]; then
    run_args+=(-e SECRET_KEY="$SECRET_KEY")
fi
# IA opcional: se pasa por nombre (-e VAR) para que la clave no aparezca en la línea de órdenes
for var in ANTHROPIC_API_KEY AI_PROVIDER AI_MODEL AI_EFFORT; do
    if [ -n "${!var:-}" ]; then
        run_args+=(-e "$var")
    fi
done
docker run "${run_args[@]}" "$IMAGE" >/dev/null

echo "⏳ Esperando a que responda /health..."
for _ in $(seq 1 30); do
    if curl -fs "http://localhost:$PORT/health" >/dev/null 2>&1; then
        echo ""
        echo "✅ PublicaBlog listo en: http://localhost:$PORT"
        echo "📊 API Status:    http://localhost:$PORT/api/status"
        echo "❤️  Health Check: http://localhost:$PORT/health"
        echo "ℹ️  Información:  http://localhost:$PORT/info"
        echo ""
        echo "🐳 Logs:  docker logs -f $CONTAINER"
        echo "🛑 Parar: docker stop $CONTAINER"
        exit 0
    fi
    sleep 1
done

echo "❌ La aplicación no respondió en 30 s. Últimas líneas del log:" >&2
docker logs --tail 30 "$CONTAINER" >&2
exit 1
