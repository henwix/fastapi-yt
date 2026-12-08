import logging
from logging.config import dictConfig

import msgspec

from app.core.configs import settings
from app.utils.datetime import get_current_utc_datetime


class JSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_record = {
            'timestamp': get_current_utc_datetime().strftime('%Y-%m-%d %H:%M:%S.%f.%z'),
            'level': record.levelname,
            'module': f'{record.name}:{record.lineno}',
            'trace_id': getattr(record, 'otelTraceID', '-'),
            'span_id_id': getattr(record, 'otelSpanID', '-'),
            'resource.service.name': getattr(record, 'otelServiceName', '-'),
            'message': record.getMessage(),
        }

        if record.exc_info:
            log_record['exception'] = self.formatException(record.exc_info)
        if hasattr(record, 'log_meta') and record.log_meta:
            log_record['log_meta'] = record.log_meta
        if hasattr(record, 'exceptions') and record.exceptions:
            log_record['exceptions'] = record.exceptions

        return msgspec.json.encode(log_record).decode()


class StringFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_record = [
            f'{get_current_utc_datetime().strftime("%Y-%m-%d %H:%M:%S.%f.%z")} ',
            f'{record.levelname} ',
            f'[{record.name}:{record.lineno}] ',
            f'[trace_id={getattr(record, "otelTraceID", "0")} span_id={getattr(record, "otelSpanID", "0")} ',
            f'resource.service.name={getattr(record, "otelServiceName", "-")}] ',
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
