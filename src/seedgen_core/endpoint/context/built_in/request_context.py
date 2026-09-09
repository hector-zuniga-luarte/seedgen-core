from dataclasses import dataclass
from dataclasses import field
from typing import Any

from fastapi import Request

from seedgen_core.foundation.data.seedgen_data import SeedGenData


@dataclass
class RequestContext(SeedGenData):
    method: str | None = None
    path: str | None = None
    url: str | None = None
    query_params: dict[str, Any] = field(default_factory=dict)
    path_params: dict[str, Any] = field(default_factory=dict)
    body: dict[str, Any] = field(default_factory=dict)

    @classmethod
    async def snapshot(cls, request: Request) -> "RequestContext":
        body = {}

        try:
            body = await request.json()
        except Exception:
            pass

        return cls(
            method=request.method,
            path=request.url.path,
            url=str(request.url),
            query_params=dict(request.query_params),
            path_params=dict(request.path_params),
            body=body,
        )
