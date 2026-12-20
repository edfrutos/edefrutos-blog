import logging
import os
import sys
from typing import Any, cast

import structlog
from flask import Flask, current_app, g, has_request_context

LOGGING_CONFIGURED = 'app_logging'


class SafeRequestIDLogFilter(logging.Filter):
    """Inyecta request_id en log records; compatible con Flask 3.x."""

    def filter(self, record: logging.LogRecord) -> bool:
        setattr(record, 'request_id', get_request_id() or '-')
        return True


def get_request_id() -> str | None:
    """Devuelve el request_id del contexto Flask actual, o None fuera de request."""
    if not has_request_context():
        return None
    cfg = cast(dict[str, Any], current_app.config)
    attr = str(cfg.get('LOG_REQUEST_ID_G_OBJECT_ATTRIBUTE', 'log_request_id'))
    value = getattr(g, attr, None)
    return str(value) if value is not None else None


def setup_logging(app: Flask) -> structlog.stdlib.BoundLogger:
    """Configura structlog con request_id y renderer según entorno."""

    level_name = os.environ.get('LOG_LEVEL', 'INFO').upper()
    log_level = getattr(logging, level_name, logging.INFO)

    cfg = cast(dict[str, Any], app.config)
    env_from_config = cfg.get('ENV')
    config_name = (
        str(env_from_config)
        if env_from_config
        else os.environ.get('FLASK_ENV', 'development')
    )
    use_json = config_name == 'production'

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
            structlog.processors.JSONRenderer() if use_json else structlog.dev.ConsoleRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(log_level)
    handler.addFilter(SafeRequestIDLogFilter())

    if use_json:
        formatter = logging.Formatter('%(message)s')
    else:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - [%(request_id)s] - %(message)s'
        )

    handler.setFormatter(formatter)

    app.logger.handlers.clear()
    app.logger.addHandler(handler)
    app.logger.setLevel(log_level)
    app.logger.propagate = False

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level)

    # "Running on http://..." y el log de peticiones de flask run; sin SQL en el log.
    logging.getLogger('werkzeug').setLevel(logging.INFO)
    logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)

    # migrations/env.py no aplica alembic.ini si la app ya configuró los logs:
    # create_app() migra después de llamar aquí y fileConfig dejaría la raíz en WARN.
    app.extensions[LOGGING_CONFIGURED] = True

    return structlog.get_logger()
