from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()


def init_db(app: Flask) -> SQLAlchemy:
    """Inicializar base de datos."""
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Importar modelos (registro en metadata SQLAlchemy)
    from . import post  # pyright: ignore[reportUnusedImport]
    from . import user  # pyright: ignore[reportUnusedImport]
    from . import destination  # pyright: ignore[reportUnusedImport]
    from . import post_send  # pyright: ignore[reportUnusedImport]
    from . import site_settings  # pyright: ignore[reportUnusedImport]
    
    return db
