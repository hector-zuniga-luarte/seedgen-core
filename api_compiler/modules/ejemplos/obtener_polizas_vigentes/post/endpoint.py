from fastapi import APIRouter
from fastapi import Request
from fastapi import status

from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.execution.process_result import ProcessResult
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.framework.decorators.at_least import at_least
from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES
from app.core.errors.error_raise import raise_seedgen_error
from app.core.framework.routing.endpoint_route import EndpointRoute

from .schemas import ObtenerPolizasVigentesRequest
from .schemas import ObtenerPolizasVigentesResponse

from ..._resources.services import get_cliente
from ..._resources.services import get_polizas_cliente
from ..._resources.services import esta_vigente

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Obtener las pólizas vigentes de un cliente"
DESCRIPTION = "Retorna las pólizas vigentes asociadas al cliente indicado."


MIN_EXECUTION_TIME_MS = 2_000

router = APIRouter()


@router.post(
    ROUTE,
    response_model=ObtenerPolizasVigentesResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **ObtenerPolizasVigentesResponse.openapi_response(),
        },
    },
)
@at_least(MIN_EXECUTION_TIME_MS)
@seedgen()
async def obtener_polizas_vigentes(
    entrada: ObtenerPolizasVigentesRequest,
    request: Request,
):

    async def init() -> None:
        codigo_cliente = str(entrada.rut).zfill(14)

        cliente = await get_cliente(
            codigo_cliente=codigo_cliente,
        )

        if not cliente:
            raise_seedgen_error(
                cod_http=status.HTTP_404_NOT_FOUND,
                mensaje="Cliente sin pólizas.",
                mensaje_tecnico="El cliente no existe en el sistema.",
            )

        polizas = await get_polizas_cliente(
            codigo_cliente=codigo_cliente,
        )

        request.state.cliente = cliente
        request.state.polizas = polizas

    async def validate() -> None:
        cliente = request.state.cliente

        if not esta_vigente(cliente):
            raise_seedgen_error(
                cod_http=status.HTTP_404_NOT_FOUND,
                mensaje="Cliente no vigente.",
                mensaje_tecnico="El cliente no está vigente en el sistema.",
            )

    async def process() -> ProcessResult:

        cliente = request.state.cliente
        polizas = request.state.polizas

        result_persist = {}

        result_respond = {
            "codigo_cliente": cliente.codigo_cliente,
            "polizas": polizas,
        }

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        pass

    async def respond(result: ProcessResult) -> ObtenerPolizasVigentesResponse:
        return ObtenerPolizasVigentesResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
