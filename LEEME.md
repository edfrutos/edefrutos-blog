# 🚀 TaskFlow v2.1.0 - Gestor de Proyectos Moderno Dockerizado

Una aplicación web completa y moderna desarrollada con Flask y empaquetada con Docker. **TaskFlow** es un gestor de proyectos con interfaz moderna, modales dinámicos, API REST robusta, y funcionalidades de producción. Diseñada para ser fácil de usar, incluso sin conocimientos técnicos previos.

## 📋 ¿Qué es esta aplicación?

Esta es una **aplicación web** que funciona como un servidor local en tu computadora. Está construida con:

- **Flask**: Un framework web de Python (como el motor de la aplicación)
- **Docker**: Una tecnología que empaqueta la aplicación para que funcione en cualquier computadora
- **HTML/CSS**: Para crear las páginas web que ves en tu navegador

## ✨ Características principales de TaskFlow

### 🎆 **Interfaz Moderna**
- 🎨 **Modales dinámicos** - Toda la información se muestra en ventanas emergentes
- ✨ **Diseño moderno** - CSS con gradientes, animaciones y efectos
- 📱 **100% Responsive** - Se adapta perfectamente a móvil, tablet y desktop
- 🔄 **Sin recarga de página** - Todas las interacciones vía AJAX

### 🚀 **Funcionalidades Avanzadas**
- 🧪 **Testing integrado** - Prueba la API directamente desde el navegador
- 📋 **Copy-to-clipboard** - Copia comandos con un solo click
- 🔔 **Notificaciones** - Alertas temporales para acciones del usuario
- 📊 **Dashboard interactivo** - Métricas y estado en tiempo real

### 🔒 **Producción Ready**
- ❤️ **Health Check** - Sistema de monitoreo automático de salud
- 🔒 **Seguridad** - Ejecuta con usuario no-root para mayor seguridad
- 🌐 **API REST** - Endpoints robustos con validación y manejo de errores
- 🐳 **Dockerizada** - Fácil instalación y ejecución en cualquier sistema

## 🎯 ¿Para qué sirve?

Esta aplicación puede usarse como:
- **Base para aprender** desarrollo web con Flask y Docker
- **Plantilla inicial** para crear tus propias aplicaciones web
- **Ejemplo práctico** de cómo dockerizar una aplicación Python
- **Servidor web local** para proyectos personales

## 📦 ¿Qué necesito para usarla?

### Opción 1: Usar la imagen de Docker Hub (Más fácil)
Solo necesitas tener **Docker** instalado en tu computadora.

### Opción 2: Construir desde el código
- **Docker** instalado
- **Git** (para descargar el código)

## 🚀 Instalación y uso

### 📥 Método 1: Usar imagen pre-construida (Recomendado)

```bash
# 1. Descargar y ejecutar la aplicación automáticamente
docker run -d -p 5003:5000 --name mi-flask-app edefrutos/flask-app:latest

# 2. Abrir en tu navegador
# Ve a: http://localhost:5003
```

### 🔧 Método 2: Construir desde el código fuente

```bash
# 1. Descargar el código
git clone <URL-del-repositorio>
cd flask-project

# 2. Construir la imagen Docker
docker build -t mi-flask-app .

# 3. Ejecutar la aplicación
./start.sh
```

## 🌐 Cómo usar la aplicación

Puerto local por defecto: **5003** (`PORT` y `FLASK_RUN_PORT` en `.env`). Con `flask run` sin `FLASK_RUN_PORT`, Flask usa 5000 — ver README sección *Puerto de desarrollo*.

Una vez que la aplicación esté ejecutándose, puedes acceder a:

### 🏠 Páginas Web (para usuarios normales)
- **Página Principal**: http://localhost:5003
  - Página de bienvenida con información general
- **Información del Sistema**: http://localhost:5003/info
  - Detalles técnicos sobre la aplicación

### 🔌 APIs (para programadores)
- **Estado de la API**: http://localhost:5003/api/status
  - Verifica si la aplicación funciona correctamente
- **Endpoint de Datos**: http://localhost:5003/api/data
  - Para enviar y recibir información en formato JSON
- **Health Check**: http://localhost:5003/health
  - Verificación rápida de salud de la aplicación

## 📂 Estructura del proyecto

```
flask-project/
├── 📝 README.md              # Este archivo (documentación)
├── 🐍 app.py                 # Código principal de la aplicación
├── 📋 requirements.txt       # Lista de dependencias Python
├── 🐳 Dockerfile             # Instrucciones para crear el contenedor
├── 🚫 .dockerignore          # Archivos a ignorar al crear el contenedor
├── ⚙️ .env.example           # Ejemplo de configuración
├── 🚀 start.sh               # Script fácil para iniciar la app
├── 🔧 run_flask.sh           # Script avanzado con más opciones
└── 📁 templates/             # Archivos HTML de las páginas web
    ├── 📄 base.html          # Plantilla base
    ├── 🏠 index.html         # Página principal
    └── ℹ️ info.html          # Página de información
```

## ⚙️ Configuración avanzada

### Variables de entorno
Puedes personalizar la aplicación usando estas variables:

```bash
# Modo de desarrollo (más información en caso de errores)
FLASK_DEBUG=True

# Puerto personalizado
PORT=5003

# Clave secreta personalizada
SECRET_KEY=mi-clave-super-secreta
```

### Ejecutar con configuración personalizada
```bash
docker run -d -p 5003:5000 \
  -e FLASK_DEBUG=True \
  -e SECRET_KEY=mi-clave-secreta \
  --name mi-flask-app \
  edefrutos/flask-app:latest
```

## 🛠️ Comandos útiles

### Comandos básicos
```bash
# Ver si la aplicación está ejecutándose
docker ps

# Ver los logs de la aplicación (para detectar problemas)
docker logs mi-flask-app

# Parar la aplicación
docker stop mi-flask-app

# Eliminar completamente la aplicación
docker stop mi-flask-app && docker rm mi-flask-app
```

### Scripts incluidos
```bash
# Iniciar con puerto automático (busca puerto disponible desde 5002)
./start.sh

# Reiniciar la aplicación
./run_flask.sh
```

## 🔍 Solución de problemas

### La aplicación no inicia
```bash
# 1. Verificar que Docker está ejecutándose
docker --version

# 2. Ver si hay errores en los logs
docker logs mi-flask-app

# 3. Verificar puertos ocupados
lsof -i :5002
```

### No puedo acceder a la página web
```bash
# 1. Verificar que el contenedor está ejecutándose
docker ps | grep flask-app

# 2. Probar la API directamente
curl http://localhost:5003/health

# 3. Intentar otro puerto
docker stop mi-flask-app
docker run -d -p 5003:5000 --name mi-flask-app edefrutos/flask-app:latest
```

### Error de permisos
```bash
# En Mac/Linux, dar permisos a los scripts
chmod +x start.sh
chmod +x run_flask.sh
```

## 📊 Especificaciones técnicas

| Característica | Descripción |
|----------------|-------------|
| **Lenguaje** | Python 3.11 |
| **Framework** | Flask 2.3.3 |
| **Servidor Web** | Gunicorn (2 workers) |
| **Base Docker** | python:3.11-alpine |
| **Puerto** | 5000 interno, configurable externamente |
| **Health Check** | Cada 30 segundos |
| **Tamaño imagen** | ~150MB (optimizada) |
| **Seguridad** | Usuario no-root |

## 📈 Monitoreo y métricas

La aplicación incluye endpoints para monitoreo:

```bash
# Estado general
curl http://localhost:5003/api/status

# Salud de la aplicación
curl http://localhost:5003/health

# Información del sistema
curl http://localhost:5003/info
```

## 🧪 Ejemplos de uso de la API

### Obtener estado de la aplicación
```bash
curl http://localhost:5003/api/status
```

### Enviar datos a la aplicación
```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"nombre": "Juan", "edad": 25}' \
  http://localhost:5003/api/data
```

## 🤝 Contribuir

Si quieres mejorar esta aplicación:

1. **Haz un fork** del proyecto
2. **Crea una rama** para tu mejora: `git checkout -b mi-mejora`
3. **Haz tus cambios** y pruébalos
4. **Envía un pull request**

## 📝 Licencia

Este proyecto está bajo licencia MIT - puedes usarlo libremente para tus proyectos.

## 🆘 Obtener ayuda

Si tienes problemas:

1. **Revisa la sección** "Solución de problemas" arriba
2. **Verifica los logs** con `docker logs mi-flask-app`
3. **Busca en Issues** del repositorio
4. **Crea un nuevo Issue** si no encuentras solución

## 🌍 Acceso Público - Docker Hub

### 📦 Imagen Disponible en Docker Hub

- **Repositorio**: https://hub.docker.com/r/edefrutos/flask-app
- **Imagen Latest**: `edefrutos/flask-app:latest`
- **Versiones disponibles**:
  - `v2.1.0` - TaskFlow con interfaz moderna y modales
  - `v2.0.0` - Versión mejorada con API robusta
  - `v1.0.0` - Versión inicial básica

### 🚀 Ejecución Rápida

```bash
# Ejecutar la última versión (TaskFlow v2.1.0)
docker run -d -p 5003:5000 --name taskflow edefrutos/flask-app:latest

# Acceder a la aplicación
open http://localhost:5003
```

### 📊 Estadísticas de la Imagen

| Información | Valor |
|--------------|-------|
| **Tamaño** | ~325MB |
| **Plataforma** | linux/amd64 |
| **Base** | python:3.11-alpine |
| **Capas** | 11 capas optimizadas |
| **Compresión** | Multi-stage build |
| **Seguridad** | Usuario no-root |

### 🔄 Versions History

#### v2.1.0 (Actual) - TaskFlow UI
- ✨ Interfaz moderna con modales dinámicos
- 🚀 Testing de API integrado en el navegador
- 📋 Funciones copy-to-clipboard
- 🔔 Notificaciones temporales
- 📱 100% responsive design

#### v2.0.0 - Enhanced API
- 🔧 API REST robusta con validación
- ❤️ Health checks mejorados
- 📊 Endpoint de métricas
- 🔒 Mejoras de seguridad
- 🌐 CORS habilitado

#### v1.0.0 - Base Version
- 🎆 Aplicación Flask básica
- 🐳 Dockerizada con Gunicorn
- 📊 APIs simples
- 🛡️ Health check básico

## 🎉 ¡Listo!

¡Tu aplicación **TaskFlow** dockerizada está lista para usar! Ve a http://localhost:5003 y disfruta de la interfaz moderna con modales dinámicos.

### 📱 **¿Qué puedes hacer ahora?**

1. **🔍 Explorar la interfaz** - Haz clic en los botones para ver los modales
2. **🧪 Probar la API** - Usa el formulario integrado para enviar datos
3. **📋 Copiar comandos** - Haz clic en los comandos para copiarlos
4. **📊 Ver métricas** - Revisa el estado del sistema en tiempo real
5. **🚀 Expandir funcionalidades** - Usa TaskFlow como base para tus proyectos

---

**🚀 TaskFlow v2.1.0 - Creado con ❤️ usando Flask + Docker + Modernas tecnologías web**
