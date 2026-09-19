from fastapi import APIRouter
from fastapi import status
from fastapi import Request
from fastapi import Depends

from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.execution.process_result import ProcessResult
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.framework.decorators.scoped_by import scoped_by

from app.core.transport.dependencies.payload import dependencia_payload
from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES

from app.core.framework.routing.endpoint_route import EndpointRoute

from .schemas import ObtenerAseguradoResponse

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Obtiene un asegurado del sistema de acuerdo a su id."
DESCRIPTION = (
    "Consulta la información de un asegurado existente "
    "de acuerdo al contexto de ejecución del usuario autenticado."
)

router = APIRouter()


@router.get(
    ROUTE,
    response_model=ObtenerAseguradoResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **ObtenerAseguradoResponse.openapi_response(),
        },
    },
)
@seedgen()
async def obtener_asegurado(
    id_asegurado: int,
    request: Request,
) -> ObtenerAseguradoResponse:

    async def init() -> None:
        data = ObtenerAseguradoResponse.example()

        request.state.data = data

    async def validate() -> None:
        pass

    async def process() -> ProcessResult:
        result_persist = {}

        result_respond = request.state.data

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        pass

    async def respond(result: ProcessResult) -> ObtenerAseguradoResponse:
        return ObtenerAseguradoResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
