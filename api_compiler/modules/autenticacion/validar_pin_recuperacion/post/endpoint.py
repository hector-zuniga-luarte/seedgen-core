from fastapi import APIRouter
from fastapi import Depends
from fastapi import status
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.configuration.loader import settings
from app.core.errors.error_raise import raise_seedgen_error
from app.core.persistence.db.database import get_db_session
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.execution.process_result import ProcessResult
from app.core.framework.decorators.at_least import at_least
from app.core.security.jwt.token_manager import generar_token
from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES
from app.core.foundation.utils.fechas import ahora_utc
from app.core.security.passwords.passwords import verificar_valor_hash
from app.core.foundation.utils.fechas import interpretar_como_utc
from app.core.framework.routing.endpoint_route import EndpointRoute

from app.objects.usuario._resources.services import get_usuario_by_email

from .schemas import ValidarPinRecuperacionRequest
from .schemas import ValidarPinRecuperacionResponse

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Validar el PIN de que permitirá generar una nueva contraseña."
DESCRIPTION = "Validar el PIN de recuperación de contraseña entregando un token de corto ciclo de vida para la generación de una nueva contraseña."

MIN_EXECUTION_TIME_MS = 2_000

router = APIRouter()


@router.post(
    ROUTE,
    response_model=ValidarPinRecuperacionResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **ValidarPinRecuperacionResponse.openapi_response(),
        },
    },
)
@at_least(MIN_EXECUTION_TIME_MS)
@seedgen()
async def validar_pin_recuperacion(
    entrada: ValidarPinRecuperacionRequest,
    request: Request,
    session: AsyncSession = Depends(get_db_session),
):

    # El status y el mensaje de error son los mismos para todos los errores de validación de PIN, para no dar pistas a un atacante sobre cuál fue el error específico.
    HTTP_400_ERROR_USUARIO = status.HTTP_400_BAD_REQUEST
    MENSAJE_ERROR_USUARIO = "Validación de PIN incorrecta."

    async def init() -> None:
        usuario = await get_usuario_by_email(
            session=session,
            email=entrada.email,
        )

        if not usuario:
            raise_seedgen_error(
                cod_http=HTTP_400_ERROR_USUARIO,
                mensaje=MENSAJE_ERROR_USUARIO,
                mensaje_tecnico="No existe usuario asociado al email.",
            )

        request.state.usuario = usuario

    async def validate() -> None:
        usuario = request.state.usuario

        if not usuario.pin_hash:
            raise_seedgen_error(
                cod_http=HTTP_400_ERROR_USUARIO,
                mensaje=MENSAJE_ERROR_USUARIO,
                mensaje_tecnico="El usuario no tiene PIN de recuperación activo.",
            )

        fecha_expira_pin = interpretar_como_utc(usuario.fecha_expira_pin)
        if fecha_expira_pin < ahora_utc():
            raise_seedgen_error(
                cod_http=HTTP_400_ERROR_USUARIO,
                mensaje=MENSAJE_ERROR_USUARIO,
                mensaje_tecnico="El PIN de recuperación expiró.",
            )

        if len(entrada.pin) != settings.PASSWORD_RESET_PIN_LENGTH:
            raise_seedgen_error(
                cod_http=HTTP_400_ERROR_USUARIO,
                mensaje=MENSAJE_ERROR_USUARIO,
                mensaje_tecnico="El PIN de recuperación debe tener 6 dígitos.",
            )

        if not verificar_valor_hash(
            entrada.pin,
            usuario.pin_hash,
        ):
            raise_seedgen_error(
                cod_http=HTTP_400_ERROR_USUARIO,
                mensaje=MENSAJE_ERROR_USUARIO,
                mensaje_tecnico="PIN no coincide.",
            )

    async def process() -> ProcessResult:
        usuario = request.state.usuario

        token_recuperacion = generar_token(
            {
                "sub": str(usuario.id_usuario),
                "email": usuario.email,
            },
            tipo="recovery",
        )

        usuario.pin_hash = None
        usuario.fecha_expira_pin = None

        result_persist = {}

        result_respond = {
            "token_recuperacion": token_recuperacion,
        }

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        await session.flush()

    async def respond(result: ProcessResult) -> ValidarPinRecuperacionResponse:
        return ValidarPinRecuperacionResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
