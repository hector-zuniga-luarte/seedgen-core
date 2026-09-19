from fastapi import APIRouter
from fastapi import Request
from fastapi import status

from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.execution.process_result import ProcessResult
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.framework.routing.endpoint_route import EndpointRoute

from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES

from .schemas import CrearAseguradoRequest
from .schemas import CrearAseguradoResponse

ROUTE = EndpointRoute.route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_201_CREATED
SUMMARY = "Crea un nuevo asegurado."
DESCRIPTION = "Registra un nuevo asegurado en el sistema."

router = APIRouter()


@router.post(
    ROUTE,
    response_model=CrearAseguradoResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **CrearAseguradoResponse.openapi_response(),
        },
    },
)
@seedgen()
async def crear_asegurado(
    entrada: CrearAseguradoRequest,
    request: Request,
) -> CrearAseguradoResponse:

    async def init() -> None:
        data = CrearAseguradoResponse.example()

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

    async def respond(result: ProcessResult) -> CrearAseguradoResponse:
        return CrearAseguradoResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
