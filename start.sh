#!/bin/bash

# Script de inicio de edefrutos-blog en puerto disponible

echo "🐍 Iniciando edefrutos-blog..."

# Encontrar puerto disponible desde 5003
port=5003
while netstat -an | grep ":$port " > /dev/null 2>&1; do
    echo "Puerto $port ocupado, probando $((port + 1))"
    port=$((port + 1))
done

echo "🚀 Puerto disponible encontrado: $port"

# Limpiar contenedor anterior si existe
docker stop edefrutos-blog 2>/dev/null && docker rm edefrutos-blog 2>/dev/null

# Ejecutar contenedor
echo "▶️  Iniciando contenedor..."
docker run -d -p $port:5000 --name edefrutos-blog edefrutos/flask-app:latest

# Esperar a que esté listo
echo "⏳ Esperando a que la aplicación esté lista..."
sleep 5

# Mostrar información
echo ""
echo "✅ ¡edefrutos-blog listo!"
echo "🌐 URL principal:  http://localhost:$port"
echo "📊 API Status:     http://localhost:$port/api/status"
echo "❤️  Health Check:  http://localhost:$port/health"
echo "ℹ️  Información:   http://localhost:$port/info"
echo ""
echo "🐳 Para ver logs:  docker logs edefrutos-blog"
echo "🛑 Para parar:     docker stop edefrutos-blog"
