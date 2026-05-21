import logging

from flask import Flask


class RequestIDLogFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool: ...


class RequestID:
    def __init__(self, app: Flask | None = None) -> None: ...
    def init_app(self, app: Flask) -> None: ...
