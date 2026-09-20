from asyncio import sleep
from datetime import timedelta

from fastapi import APIRouter
from fastapi import Depends
from fastapi import Request
from pydantic import BaseModel

from seedgen_core.endpoint.context.loaded.endpoint_context import EndpointContext
from seedgen_core.endpoint.token.seedgen_token_dependency import (
    get_endpoint_context,
)
from seedgen_core.endpoint.token.seedgen_token_factory import (
    SeedGenTokenFactory,
)
from seedgen_core.endpoint.token.seedgen_token_param import SeedGenTokenParam
from seedgen_core.execution.manager.seedgen_endpoint_execution_manager import seedgen

router = APIRouter()


class AuthenticatedRequest(BaseModel):
    nombre: str
    cantidad: int


endpoint_context = EndpointContext(
    identity={
        "id_usuario": 4,
        "email": "admin@seedgen.cl",
        "id_perfil": 2,
    },
    client={
        "system": "seedgen api",
        "environment": "desarrollo",
    },
    shared={
        "unidades_organizacionales": [
            1,
            2,
            3,
        ],
    },
)


param = SeedGenTokenParam(
    endpoint_context=endpoint_context,
    expires_in=timedelta(seconds=20_000),
)

token = SeedGenTokenFactory().create(param)

print("====================================")
print("TOKEN PARAMS:")
print(token)
print("====================================")


@router.post("/authenticated/{id_recurso}")
@seedgen(debug=True)
async def authenticated(
    id_recurso: int,
    data: AuthenticatedRequest,
    request: Request,
    endpoint_context: EndpointContext = Depends(
        get_endpoint_context,
    ),
):
    await sleep(1.5)

    raise ValueError("This is a test error to demonstrate the SeedGen error handler.")

    return {
        "id_recurso": id_recurso,
        "data": data.to_dict() if hasattr(data, "to_dict") else data.model_dump(),
        "endpoint_context": endpoint_context.to_dict(),
    }
