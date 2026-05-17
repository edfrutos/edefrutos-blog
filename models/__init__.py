from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()

def init_db(app):
    """Inicializar base de datos"""
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Importar modelos
    from . import user, post
    
    return db
