from fastapi import Request, Response
from opentelemetry import trace

from app.core.configs import settings


async def request_id_middleware(request: Request, call_next) -> Response:
    span_ctx = trace.get_current_span().get_span_context()
    trace_id = trace.format_trace_id(trace_id=span_ctx.trace_id) if span_ctx.is_valid else settings.trace_default_value
    request.state.trace_id = trace_id

    response: Response = await call_next(request)

    response.headers[settings.trace_id_request_header] = trace_id
    return response
