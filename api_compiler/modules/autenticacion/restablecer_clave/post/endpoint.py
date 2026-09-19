from fastapi import APIRouter
from fastapi import Depends
from fastapi import status
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date

from app.core.errors.error_raise import raise_seedgen_error
from app.core.persistence.db.database import get_db_session
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.execution.process_result import ProcessResult
from app.core.framework.decorators.at_least import at_least
from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES
from app.core.transport.dependencies.payload import obtener_payload_token
from app.core.foundation.utils.formato import formatea_fecha
from app.core.foundation.utils.formato import formatea_fecha_hora_local_al_minuto
from app.core.foundation.utils.fechas import ahora_utc
from app.core.foundation.utils.fechas import interpretar_como_utc
from app.core.security.passwords.passwords import check_password_policy
from app.core.configuration.loader import settings
from app.core.security.passwords.passwords import generar_clave_hash
from app.core.framework.routing.endpoint_route import EndpointRoute

from app.objects.usuario.model import UsuarioModel
from app.objects._resources.canonical import get_model_instance

from .schemas import RestablecerClaveRequest
from .schemas import RestablecerClaveResponse

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Restablecer la contraseña mediante token de recuperación."
DESCRIPTION = "Permite restablecer una nueva contraseña utilizando un token temporal obtenido luego de validar el PIN de recuperación enviado al correo electrónico."


MIN_EXECUTION_TIME_MS = 2_000

router = APIRouter()


@router.post(
    ROUTE,
    response_model=RestablecerClaveResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **RestablecerClaveResponse.openapi_response(),
        },
    },
)
@at_least(MIN_EXECUTION_TIME_MS)
@seedgen()
async def restablecer_clave(
    entrada: RestablecerClaveRequest,
    request: Request,
    session: AsyncSession = Depends(get_db_session),
):

    MENSAJE_ERROR = "No se puede restablecer la contraseña."

    async def init() -> None:
        try:
            payload_jwt = obtener_payload_token(entrada.token_recuperacion)

        except Exception as e:
            raise_seedgen_error(
                cod_http=status.HTTP_401_UNAUTHORIZED,
                mensaje="Token inválido.",
                mensaje_tecnico=str(e),
            )

        usuario = await get_model_instance(
            session=session,
            model=UsuarioModel,
            id_usuario=int(payload_jwt["sub"]),
        )

        if not usuario:
            raise_seedgen_error(
                cod_http=status.HTTP_404_NOT_FOUND,
                mensaje=MENSAJE_ERROR,
                mensaje_tecnico="No existe usuario asociado al token.",
            )

        request.state.usuario = usuario
        request.state.payload_jwt = payload_jwt

    async def validate() -> None:
        usuario = request.state.usuario
        payload = request.state.payload_jwt

        if payload["tipo"] != "recovery":
            raise_seedgen_error(
                cod_http=status.HTTP_400_BAD_REQUEST,
                mensaje=MENSAJE_ERROR,
                mensaje_tecnico="El token entregado no corresponde a un token de recuperación.",
            )

        if not usuario.activo:
            raise_seedgen_error(
                cod_http=status.HTTP_401_UNAUTHORIZED,
                mensaje=MENSAJE_ERROR,
                mensaje_tecnico="El usuario no está activo en el sistema.",
            )

        if usuario.fecha_fin_vig is not None and usuario.fecha_fin_vig < date.today():
            raise_seedgen_error(
                cod_http=status.HTTP_401_UNAUTHORIZED,
                mensaje=MENSAJE_ERROR,
                mensaje_tecnico=f"El usuario ha sobrepasado la fecha de fin de vigencia en el sistema (fecha_fin_vig = {formatea_fecha(usuario.fecha_fin_vig)}).",
            )

        fecha_bloq_hasta = interpretar_como_utc(usuario.fecha_bloq_hasta)
        if fecha_bloq_hasta is not None and fecha_bloq_hasta > ahora_utc():
            raise_seedgen_error(
                cod_http=status.HTTP_403_FORBIDDEN,
                mensaje=MENSAJE_ERROR,
                mensaje_tecnico=f"El usuario está bloqueado porque aún no se cumple el tiempo de bloqueo respectivo por sobrepasar la cantidad de intentos fallidos (máximos intentos fallidos = {settings.MAX_CANT_INTENTOS_FALLIDOS}; fecha fin de bloqueo = {formatea_fecha_hora_local_al_minuto(usuario.fecha_bloq_hasta)})",
            )

        if payload["email"] != usuario.email:
            raise_seedgen_error(
                cod_http=status.HTTP_401_UNAUTHORIZED,
                mensaje=MENSAJE_ERROR,
                mensaje_tecnico=f"El e-mail del usuario no coincide con el almacenado en el token.",
            )

        # Se valida la nueva contraseña
        check_password_policy(entrada.nueva_clave)

    async def process() -> ProcessResult:
        usuario = request.state.usuario

        usuario.clave_hash = generar_clave_hash(entrada.nueva_clave)

        result_persist = {}

        result_respond = {
            "mensaje": "La contraseña se ha restablecido correctamente.",
        }

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        await session.flush()

    async def respond(result: ProcessResult) -> RestablecerClaveResponse:
        return RestablecerClaveResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
