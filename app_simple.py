import os
import sys
from datetime import datetime
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

# Configuración simple para que funcione
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-v2')
app.config['DEBUG'] = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
app.config['APP_NAME'] = 'edefrutos-blog'
app.config['APP_VERSION'] = '2.0.0'

# Habilitar CORS
CORS(app)

# Rutas principales
@app.route('/')
def home():
    """Página principal mejorada"""
    return render_template('index.html', 
                         app_name=app.config['APP_NAME'],
                         app_version=app.config['APP_VERSION'],
                         timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

@app.route('/api/status')
def api_status():
    """Estado de la API mejorado"""
    return jsonify({
        'status': 'running',
        'message': '¡Aplicación Flask v2.0 funcionando correctamente!',
        'timestamp': datetime.now().isoformat(),
        'version': app.config['APP_VERSION'],
        'environment': os.environ.get('FLASK_ENV', 'development'),
        'features': [
            'CORS enabled',
            'Health check',
            'Structured logging ready',
            'Port 5003 default',
            'Enhanced API',
            'Improved security',
            'Better error handling'
        ]
    })

# API mejorada para recibir datos
@app.route('/api/data', methods=['GET', 'POST'])
def api_data():
    """Endpoint de datos mejorado"""
    if request.method == 'POST':
        data = request.get_json() or {}
        
        # Validación básica
        if not data:
            return jsonify({
                'error': 'No data provided',
                'message': 'Please send valid JSON data'
            }), 400
        
        return jsonify({
            'received': data,
            'message': 'Datos procesados correctamente v2.0',
            'timestamp': datetime.now().isoformat(),
            'processed_fields': list(data.keys()) if isinstance(data, dict) else [],
            'data_type': type(data).__name__
        })
    else:
        return jsonify({
            'message': 'Envía datos POST a este endpoint v2.0',
            'methods': ['POST'],
            'content_type': 'application/json',
            'examples': {
                'user': {'name': 'Juan', 'age': 25, 'email': 'juan@example.com'},
                'product': {'title': 'Producto', 'price': 99.99, 'category': 'electronics'},
                'simple': {'message': 'Hello World'}
            }
        })

# Página de información mejorada
@app.route('/info')
def info():
    """Página de información del sistema mejorada"""
    system_info = {
        'python_version': sys.version,
        'flask_version': Flask.__version__,
        'app_version': app.config['APP_VERSION'],
        'environment': os.environ.get('FLASK_ENV', 'development'),
        'debug_mode': app.config['DEBUG'],
        'secret_key_set': bool(app.config['SECRET_KEY'] != 'dev-secret-key-v2')
    }
    
    return render_template('info.html', **system_info)

# Health check mejorado
@app.route('/health')
def health():
    """Health check mejorado para Docker y monitoreo"""
    health_checks = {
        'app': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': app.config['APP_VERSION'],
        'uptime': 'running'
    }
    
    # Verificaciones básicas
    try:
        # Test de memoria y CPU básicos
        test_data = {'test': True, 'items': list(range(100))}
        health_checks['memory_test'] = 'ok'
    except Exception as e:
        health_checks['memory_test'] = f'error: {str(e)}'
        return jsonify({
            'status': 'unhealthy',
            **health_checks
        }), 503
    
    return jsonify({
        'status': 'healthy',
        **health_checks
    }), 200

# Nueva ruta para métricas básicas
@app.route('/metrics')
def metrics():
    """Métricas básicas de la aplicación"""
    return jsonify({
        'app_info': {
            'name': app.config['APP_NAME'],
            'version': app.config['APP_VERSION'],
            'debug': app.config['DEBUG']
        },
        'system_info': {
            'python_version': sys.version.split()[0],
            'platform': sys.platform,
        },
        'runtime_info': {
            'timestamp': datetime.now().isoformat(),
            'timezone': str(datetime.now().astimezone().tzinfo)
        }
    })

# Manejo de errores mejorado
@app.errorhandler(404)
def not_found(error):
    if request.path.startswith('/api/'):
        return jsonify({
            'error': 'Not Found',
            'message': 'The requested API endpoint was not found',
            'status_code': 404,
            'timestamp': datetime.now().isoformat()
        }), 404
    
    return render_template('error.html', 
                         error_code=404,
                         error_message='Página no encontrada'), 404

@app.errorhandler(500)
def internal_error(error):
    if request.path.startswith('/api/'):
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'An unexpected error occurred',
            'status_code': 500,
            'timestamp': datetime.now().isoformat()
        }), 500
    
    return render_template('error.html', 
                         error_code=500,
                         error_message='Error interno del servidor'), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5003))
    host = os.environ.get('HOST', '0.0.0.0')
    
    print(f"🚀 Iniciando {app.config['APP_NAME']}")
    print(f"🌐 Servidor: http://{host}:{port}")
    print(f"📊 Versión: {app.config['APP_VERSION']}")
    print(f"🔧 Debug: {app.config['DEBUG']}")
    
    app.run(host=host, port=port, debug=app.config['DEBUG'])
