from .api import api_bp
from .auth import auth_bp  
from .admin import admin_bp
from . import destinations  # noqa: F401  # pyright: ignore[reportUnusedImport]  (registra rutas en admin_bp)
from . import blog_ai  # noqa: F401  # pyright: ignore[reportUnusedImport]  (registra rutas en admin_bp)
from . import sends  # noqa: F401  # pyright: ignore[reportUnusedImport]  (registra rutas en admin_bp)

__all__ = ['api_bp', 'auth_bp', 'admin_bp']
