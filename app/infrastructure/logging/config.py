import logging
from logging.config import dictConfig

import msgspec

from app.core.configs import settings
from app.utils.datetime import get_current_utc_datetime


class BaseFormatter(logging.Formatter):
    def get_time(self) -> str:
        return get_current_utc_datetime().strftime('%Y-%m-%d %H:%M:%S.%f%z')

    def get_module(self, record: logging.LogRecord) -> str:
        return f'{record.name}:{record.lineno}'

    def get_trace_id(self, record: logging.LogRecord) -> str:
        return getattr(record, 'otelTraceID', settings.trace_default_value)

    def get_span_id(self, record: logging.LogRecord) -> str:
        return getattr(record, 'otelSpanID', settings.trace_default_value)

    def get_service_name(self, record: logging.LogRecord) -> str:
        return getattr(record, 'otelServiceName', '-')


class JSONFormatter(BaseFormatter):
    def format(self, record: logging.LogRecord) -> str:
        log_record = {
            'timestamp': self.get_time(),
            'level': record.levelname,
            'module': self.get_module(record=record),
            'trace_id': self.get_trace_id(record=record),
            'span_id': self.get_span_id(record=record),
            'resource.service.name': self.get_service_name(record=record),
            'message': record.getMessage(),
        }

        if record.exc_info:
            log_record['exception'] = self.formatException(record.exc_info)
        if hasattr(record, 'log_meta') and record.log_meta:
            log_record['log_meta'] = record.log_meta
        if hasattr(record, 'exceptions') and record.exceptions:
            log_record['exceptions'] = record.exceptions

        return msgspec.json.encode(log_record).decode()


class StringFormatter(BaseFormatter):
    def format(self, record: logging.LogRecord) -> str:
        log_record = [
            f'{self.get_time()} ',
            f'{record.levelname} ',
            f'[{self.get_module(record=record)}] ',
            f'[trace_id={self.get_trace_id(record=record)} span_id={self.get_span_id(record=record)} ',
            f'resource.service.name={self.get_service_name(record=record)}] ',
            f'- {record.getMessage()}',
        ]

        if hasattr(record, 'log_meta') and record.log_meta:
            log_record.append(f'\nlog_meta:{msgspec.json.encode(record.log_meta).decode()}')
        if hasattr(record, 'exceptions') and record.exceptions:
            log_record.append(f'\nexceptions:{msgspec.json.encode(record.exceptions).decode()}')
        if record.exc_info:
            log_record.append(self.formatException(record.exc_info))

        return ''.join(log_record)


log_config = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'json': {
            '()': JSONFormatter,
        },
        'string': {
            '()': StringFormatter,
        },
    },
    'filters': {
        'favicon_filter': {
            '()': 'app.infrastructure.logging.filters.FaviconFilter',
        },
        'metrics_filter': {
            '()': 'app.infrastructure.logging.filters.MetricsFilter',
        },
    },
    'handlers': {
        'logger_console': {
            'level': settings.logging_level,
            'class': 'logging.StreamHandler',
            'formatter': 'string' if settings.debug else 'json',
            'filters': ['favicon_filter', 'metrics_filter'],
        },
    },
    'loggers': {
        'root': {
            'level': 'DEBUG',
            'handlers': ['logger_console'],
            'propagate': False,
        },
        'uvicorn': {
            'level': 'DEBUG',
            'handlers': ['logger_console'],
            'propagate': False,
        },
        'uvicorn.access': {
            'level': 'DEBUG',
            'handlers': ['logger_console'],
            'propagate': False,
        },
        'uvicorn.error': {
            'level': 'DEBUG',
            'handlers': ['logger_console'],
            'propagate': False,
        },
    },
}


def configure_logging():
    dictConfig(config=log_config)
