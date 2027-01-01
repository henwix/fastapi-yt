from dataclasses import dataclass
from typing import Any

import httpx2

from app.application.common.interfaces.http_client import IHttpClient
from app.domain.common.exceptions.http import HttpRequestError, HttpResponseError


@dataclass
class Httpx2Client(IHttpClient):
    _httpx2_client: httpx2.AsyncClient

    async def _request(
        self,
        method: str,
        url: str,
        params: dict | None = None,
        data: dict | None = None,
        headers: dict | None = None,
    ) -> Any:
        try:
            response = await self._httpx2_client.request(
                method=method,
                url=url,
                params=params,
                data=data,
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
        except httpx2.RequestError as e:
            raise HttpRequestError(url=url, method=method, error_detail=str(e)) from e
        except httpx2.HTTPStatusError as e:
            response = e.response
            raise HttpResponseError(
                url=url,
                method=method,
                error_detail=response.text,
                status_code=response.status_code,
            ) from e

    async def get(
        self,
        url: str,
        params: dict | None = None,
        headers: dict | None = None,
    ) -> Any:
        return await self._request(method='get', url=url, params=params, headers=headers)

    async def post(
        self,
        url: str,
        params: dict | None = None,
        headers: dict | None = None,
        data: dict | None = None,
    ) -> Any:
        return await self._request(method='post', url=url, params=params, headers=headers, data=data)
