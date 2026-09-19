import time
import socket
import platform
import psutil
from fastapi import APIRouter
from fastapi import Depends
from fastapi import Request
from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from typing import Any

from app.core.transport.dependencies.payload import dependencia_payload
from app.core.persistence.db.database import get_db_session
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.configuration.loader import settings
from app.core.foundation.utils.formato import formatea_tiempo
from app.core.foundation.services.token_blacklist import REDIS_USED, redis as redis_lib
from app.core.foundation.utils.visibilidad import muestra_datos_sensibles
from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES
from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.execution.process_result import ProcessResult
from app.core.framework.routing.endpoint_route import EndpointRoute
from app.core.framework.routing.endpoint_route import EndpointRoute

from .schemas import SistemaInfoResponse

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Entrega información general del sistema."
DESCRIPTION = (
    "Entrega información propia del sistema y parámetros operativos del mismo."
)

start_time = time.time()

router = APIRouter()


@router.get(
    ROUTE,
    response_model=SistemaInfoResponse,
    status_code=status.HTTP_200_OK,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        status.HTTP_200_OK: {
            **STANDARD_RESPONSES[status.HTTP_200_OK],
            **SistemaInfoResponse.openapi_response(),
        },
    },
)
@seedgen()
async def info(
    request: Request,
    payload: dict = Depends(dependencia_payload(PREFIX_ROUTE)),
    session: AsyncSession = Depends(get_db_session),
):
    async def init() -> None:
        pass

    async def validate() -> None:
        pass

    async def process() -> ProcessResult:

        uptime = time.time() - start_time
        tiempo_formateado = formatea_tiempo(uptime)

        # Ping a la base de datos
        try:
            result = await session.execute(text(settings.DB_SQL_TEST))

            db_status = (
                settings.MSG_OK if result.scalar_one() == 1 else settings.MSG_ERR
            )
            db_status_detalle = settings.MSG_OK

        except Exception as e:
            db_status = settings.MSG_NO_OK
            db_status_detalle = f"error: {str(e)}"

        # Estado de Redis
        if REDIS_USED and redis_lib is not None:
            try:
                redis_operativo = await redis_lib.from_url(settings.REDIS_URL).ping()

                redis_status = (
                    settings.MSG_OK if redis_operativo else settings.MSG_NO_OK
                )

            except Exception as e:
                redis_status = f"error: {str(e)}"

        else:
            redis_status = "No configurado"

        result_persist = {}

        result_respond = {
            "sistema": settings.APP_NAME,
            "versión": settings.APP_VERSION,
            "ambiente": settings.APP_CURRENT_ENV,
            "conexión_bd": db_status,
            "estado_sistema": settings.MSG_OPERATIVO,
            "estado_redis": redis_status,
        }

        muestra = muestra_datos_sensibles(payload)

        if muestra:
            result_respond["host"] = socket.gethostname()
            result_respond["detalle_conexion_bd"] = db_status_detalle
            result_respond["sistema_operativo"] = platform.system()
            result_respond["version_os"] = platform.version()
            result_respond["release_os"] = platform.release()
            result_respond["arquitectura"] = platform.machine()
            result_respond["procesador"] = platform.processor()
            result_respond["cpu_nucleos"] = psutil.cpu_count(logical=True)
            result_respond["tiempo_activo_sistema"] = tiempo_formateado.strip()
            result_respond["tiempo_activo_sistema_segundos"] = round(
                uptime,
                2,
            )

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        pass

    async def respond(result: ProcessResult) -> SistemaInfoResponse:
        return SistemaInfoResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
