from fastapi import APIRouter
from fastapi import Request
from fastapi import status

from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.execution.process_result import ProcessResult
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.framework.routing.endpoint_route import EndpointRoute

from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES

from .schemas import AsignarLiquidadorRequest
from .schemas import AsignarLiquidadorResponse

ROUTE = EndpointRoute.route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Asigna un liquidador a un siniestro."
DESCRIPTION = "Asocia un liquidador responsable a un siniestro identificado por su id."

router = APIRouter()


@router.patch(
    ROUTE,
    response_model=AsignarLiquidadorResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **AsignarLiquidadorResponse.openapi_response(),
        },
    },
)
@seedgen()
async def asignar_liquidador(
    id_siniestro: int,
    entrada: AsignarLiquidadorRequest,
    request: Request,
) -> AsignarLiquidadorResponse:

    async def init() -> None:
        data = AsignarLiquidadorResponse.example()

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

    async def respond(result: ProcessResult) -> AsignarLiquidadorResponse:
        return AsignarLiquidadorResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
