from uuid import uuid7

from fastapi import Request, Response


async def request_id_middleware(request: Request, call_next) -> Response:
    request_id = uuid7()
    request.state.request_id = request_id
    response: Response = await call_next(request)
    response.headers['X-Request-ID'] = str(request_id)
    return response
