#!/bin/bash

# Función para encontrar puerto disponible
find_available_port() {
    local port=$1
    while lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; do
        echo "Puerto $port ocupado, probando puerto $((port + 1))"
        port=$((port + 1))
    done
    echo $port
}

# Buscar puerto disponible comenzando desde 5003
AVAILABLE_PORT=$(find_available_port 5003)

echo "🚀 Iniciando edefrutos-blog en puerto $AVAILABLE_PORT"

# Parar contenedor anterior si existe
docker stop edefrutos-blog 2>/dev/null || true
docker rm edefrutos-blog 2>/dev/null || true

# Ejecutar nuevo contenedor
docker run -d -p $AVAILABLE_PORT:5000 --name edefrutos-blog edefrutos/flask-app:latest

echo "✅ edefrutos-blog ejecutándose en: http://localhost:$AVAILABLE_PORT"
echo "📊 API Status:    http://localhost:$AVAILABLE_PORT/api/status"
echo "❤️  Health Check: http://localhost:$AVAILABLE_PORT/health"
