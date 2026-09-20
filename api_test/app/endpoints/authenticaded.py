import asyncio
from datetime import timedelta
from fastapi import APIRouter, Depends, Request

from seedgen_core.endpoint.context.loaded.endpoint_context import EndpointContext
from seedgen_core.endpoint.token.seedgen_token_dependency import get_endpoint_context
from seedgen_core.endpoint.token.seedgen_token_factory import (
    SeedGenTokenFactory,
)
from seedgen_core.endpoint.token.seedgen_token_param import SeedGenTokenParam
from seedgen_core.execution.manager.seedgen_endpoint_execution_manager import seedgen

router = APIRouter()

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
        ]
    },
)


param = SeedGenTokenParam(
    endpoint_context=endpoint_context,
    expires_in=timedelta(seconds=20_000),
)

token = SeedGenTokenFactory().create(param)

print("====================================")
print("TOKEN:")
print(token)
print("====================================")


@router.get("/authenticated")
@seedgen(debug=True)
async def authenticated(
    request: Request,
    endpoint_context: EndpointContext = Depends(get_endpoint_context),
):
    await asyncio.sleep(1.5)

    raise ValueError("This is a test error to demonstrate the SeedGen error handler.")

    return endpoint_context.to_dict()
