import logging
import os

import structlog
from flask import Flask
from flask_log_request_id import RequestIDLogFilter
import sys

def setup_logging(app: Flask) -> logging.Logger:
    """Configurar logging estructurado para la aplicación"""
    
    # Configurar nivel de logging
    level_name = os.environ.get('LOG_LEVEL', 'INFO').upper()
    log_level = getattr(logging, level_name, logging.INFO)
    
    # Configurar structlog
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer() if not app.debug else structlog.dev.ConsoleRenderer()
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # Configurar el handler principal
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(log_level)
    
    # Agregar filtro de Request ID
    handler.addFilter(RequestIDLogFilter())
    
    # Configurar formateo
    if app.debug:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - [%(request_id)s] - %(message)s'
        )
    else:
        formatter = logging.Formatter('%(message)s')
    
    handler.setFormatter(formatter)
    
    # Configurar logger de Flask
    app.logger.handlers.clear()
    app.logger.addHandler(handler)
    app.logger.setLevel(log_level)
    app.logger.propagate = False
    
    # Configurar logger raíz
    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level)
    
    # Silenciar logs muy verbosos en desarrollo
    if app.debug:
        logging.getLogger('werkzeug').setLevel(logging.WARNING)
    
    return structlog.get_logger()
