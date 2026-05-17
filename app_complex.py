import os
import sys
from datetime import datetime
from flask import Flask, jsonify, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_required, current_user, login_user, logout_user
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from prometheus_flask_exporter import PrometheusMetrics
import structlog

# Importaciones locales
from config.config import config_by_name
from models import init_db, db
from models.user import User
from models.post import Post
from utils.logging_config import setup_logging
from views import api_bp, auth_bp, admin_bp

def create_app(config_name=None):
    """Factory function para crear la aplicación Flask"""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    app = Flask(__name__)
    
    # Configuración
    app.config.from_object(config_by_name.get(config_name, config_by_name['default']))
    
    # Inicializar extensiones
    db = init_db(app)
    CORS(app)
    
    # JWT Manager
    jwt = JWTManager(app)
    
    # Login Manager
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor inicia sesión para acceder a esta página.'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Métricas de Prometheus
    metrics = PrometheusMetrics(app)
    metrics.info('app_info', 'Application info', version='2.0.0')
    
    # Logging estructurado
    setup_logging(app)
    logger = structlog.get_logger()
    
    # Registrar Blueprints
    from views.main import main_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    # Crear tablas en el contexto de la aplicación
    with app.app_context():
        db.create_all()
        
        # Crear usuario admin por defecto
        if not User.query.filter_by(username='admin').first():
            admin = User.create_user(
                username='admin',
                email='admin@example.com',
                password='admin123',
                first_name='Administrator',
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
            logger.info("Usuario admin creado", username="admin")
    
    logger.info("Aplicación Flask inicializada", config=config_name)
    return app

# Crear la aplicación
app = create_app()

# Rutas principales (para compatibilidad con versión anterior)
@app.route('/')
def home():
    """Página principal"""
    posts = Post.query.filter_by(is_published=True).order_by(Post.published_at.desc()).limit(5).all()
    return render_template('index.html', 
                         app_name=app.config['APP_NAME'],
                         timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                         posts=posts)

@app.route('/api/status')
def api_status():
    """Estado de la API"""
    return jsonify({
        'status': 'running',
        'message': '¡Aplicación Flask funcionando correctamente!',
        'timestamp': datetime.now().isoformat(),
        'version': app.config['APP_VERSION'],
        'environment': os.environ.get('FLASK_ENV', 'development'),
        'database': 'connected' if db.engine else 'disconnected',
        'users_count': User.query.count(),
        'posts_count': Post.query.count()
    })

@app.route('/health')
def health():
    """Health check para Docker y monitoreo"""
    try:
        # Verificar conexión a base de datos
        db.session.execute('SELECT 1')
        db_status = 'healthy'
    except Exception as e:
        db_status = f'unhealthy: {str(e)}'
        return jsonify({
            'status': 'unhealthy',
            'database': db_status,
            'timestamp': datetime.now().isoformat()
        }), 503
    
    return jsonify({
        'status': 'healthy',
        'database': db_status,
        'timestamp': datetime.now().isoformat()
    }), 200

@app.route('/info')
def info():
    """Página de información del sistema"""
    return render_template('info.html',
                         python_version=sys.version,
                         flask_version=Flask.__version__,
                         app_version=app.config['APP_VERSION'],
                         environment=os.environ.get('FLASK_ENV', 'development'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5003))
    host = os.environ.get('HOST', '0.0.0.0')
    app.run(host=host, port=port, debug=app.config['DEBUG'])
