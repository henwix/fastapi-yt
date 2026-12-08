import logging


class FaviconFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        return '/favicon.ico' not in record.getMessage()


class MetricsFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        return 'GET /metrics' not in record.getMessage()
