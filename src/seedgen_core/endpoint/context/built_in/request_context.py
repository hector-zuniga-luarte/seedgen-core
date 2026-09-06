from dataclasses import dataclass, field
from typing import Any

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
    def snapshot(cls, request) -> "RequestContext":

        return cls(
            method="POST",
            path="/autenticacion/login",
            url="http://localhost:8001/autenticacion/login",
            query_params={},
            path_params={},
            body={
                "email": "admin@seedgen.cl",
                "clave": "***********",
            },
        )
