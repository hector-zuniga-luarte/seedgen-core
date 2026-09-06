from datetime import timedelta
from fastapi import APIRouter, Depends

from seedgen_core.endpoint.context.abstract.endpoint_context import EndpointContext
from seedgen_core.endpoint.context.abstract.shared_context import SharedContext
from seedgen_core.endpoint.token.seedgen_token_dependency import get_endpoint_context
from seedgen_core.endpoint.token.seedgen_token_factory import (
    SeedGenTokenFactory,
)
from seedgen_core.endpoint.token.seedgen_token_param import SeedGenTokenParam
from seedgen_core.execution.seedgen_endpoint_execution_manager import seedgen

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
)

shared_context = SharedContext(data={})

param = SeedGenTokenParam(
    endpoint_context=endpoint_context,
    shared_context=shared_context,
    expires_in=timedelta(seconds=20_000),
)

token = SeedGenTokenFactory().create(param)

print("====================================")
print("TOKEN:")
print(token)
print("====================================")


@router.get("/authenticated")
@seedgen()
async def authenticated(
    endpoint_context: EndpointContext = Depends(get_endpoint_context),
):
    print(">>> endpoint")

    return endpoint_context.to_dict()
