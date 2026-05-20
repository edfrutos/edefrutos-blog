import logging

class RequestIDLogFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool: ...
