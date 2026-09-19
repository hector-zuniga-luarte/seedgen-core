import time

from fastapi import APIRouter
from fastapi import Depends
from fastapi import Request
from fastapi import status
from datetime import datetime
from datetime import timezone

from app.core.transport.dependencies.payload import dependencia_payload
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.foundation.utils.formato import formatea_tiempo
from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES
from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.execution.process_result import ProcessResult
from app.core.framework.routing.endpoint_route import EndpointRoute

from .schemas import SistemaInfoTokenResponse

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Información del token de acceso actual."
DESCRIPTION = (
    "Entrega información básica sobre el token de acceso del usuario autenticado."
)

start_time = time.time()

router = APIRouter()


@router.get(
    ROUTE,
    response_model=SistemaInfoTokenResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **SistemaInfoTokenResponse.openapi_response(),
        },
    },
)
@seedgen()
async def info_token(
    request: Request,
    payload: dict = Depends(dependencia_payload(PREFIX_ROUTE)),
):
    async def init() -> None:
        pass

    async def validate() -> None:
        pass

    async def process() -> ProcessResult:
        ahora = datetime.now(tz=timezone.utc).timestamp()
        tiempo_expiracion = payload.get("exp", 0)
        tiempo_restante_seg = max(0, tiempo_expiracion - ahora)
        tiempo_restante_str = formatea_tiempo(tiempo_restante_seg).strip()

        result_persist = {}

        result_respond = {
            "id": int(payload.get("id_usuario")),
            "email": payload.get("email"),
            "nom_completo": payload.get("nom_completo"),
            "id_perfil": payload.get("id_perfil"),
            "tiempo_restante": tiempo_restante_str,
            "tiempo_restante_segundos": round(tiempo_restante_seg, 2),
        }

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        pass

    async def respond(result: ProcessResult) -> SistemaInfoTokenResponse:
        return SistemaInfoTokenResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
