from fastapi import APIRouter
from fastapi import Request
from fastapi import status

from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.execution.process_result import ProcessResult
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.framework.routing.endpoint_route import EndpointRoute

from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES

from .schemas import ObtenerSiniestroResponse

ROUTE = EndpointRoute.route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Obtiene un siniestro por su id."
DESCRIPTION = "Consulta el detalle de un siniestro existente identificado por su id."

router = APIRouter()


@router.get(
    ROUTE,
    response_model=ObtenerSiniestroResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **ObtenerSiniestroResponse.openapi_response(),
        },
    },
)
@seedgen()
async def obtener_siniestro(
    id_siniestro: int,
    request: Request,
) -> ObtenerSiniestroResponse:

    async def init() -> None:
        data = ObtenerSiniestroResponse.example()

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

    async def respond(result: ProcessResult) -> ObtenerSiniestroResponse:
        return ObtenerSiniestroResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
