from fastapi import APIRouter

from seedgen_core.compiler.routers.endpoint_route import EndpointRoute

router = APIRouter()


ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)


@router.get(ROUTE)
async def hello():
    return {"message": "Hello from seedGen compiler"}
