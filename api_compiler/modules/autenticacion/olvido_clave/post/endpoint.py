from fastapi import APIRouter
from fastapi import Depends
from fastapi import Request
from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.templates._resources.renderers import render_olvido_clave_email
from app.core.foundation.services.email import envia_email
from app.core.persistence.db.database import get_db_session
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.foundation.utils.formato import formatea_fecha_hora_local_al_minuto
from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES
from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.execution.process_result import ProcessResult
from app.core.framework.decorators.at_least import at_least
from app.core.framework.routing.endpoint_route import EndpointRoute

from app.modules.autenticacion.olvido_clave.post.schemas import OlvidoClaveRequest
from app.modules.autenticacion.olvido_clave.post.schemas import OlvidoClaveResponse
from app.modules.autenticacion.olvido_clave.post._resources.utils import (
    generar_pin_recuperacion,
)
from app.modules.autenticacion.olvido_clave.post._resources.services import (
    guardar_pin_recuperacion,
)

from app.objects.usuario._resources.services import get_usuario_by_email
from app.objects.param._resources.services import valor_parametro

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Solicitar restablecimiento de contraseña."
DESCRIPTION = "Permite al usuario solicitar instrucciones para restablecer su contraseña mediante la entrega de un PIN de validación."

MIN_EXECUTION_TIME_MS = 4_000

router = APIRouter()


@router.post(
    ROUTE,
    response_model=OlvidoClaveResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **OlvidoClaveResponse.openapi_response(),
        },
    },
)
@at_least(MIN_EXECUTION_TIME_MS)
@seedgen()
async def olvido_clave(
    entrada: OlvidoClaveRequest,
    request: Request,
    session: AsyncSession = Depends(get_db_session),
):

    # Definimos el mensaje de éxito que se devolverá al usuario, independientemente de si el correo electrónico existe o no en la base de datos. Esto es para evitar revelar información sobre la existencia de usuarios en el sistema.
    DATA_MENSAJE_EXITO = {
        "mensaje": (
            "Si el e-mail es correcto, recibirás las instrucciones para restablecer tu contraseña."
        )
    }

    async def init() -> None:
        usuario = await get_usuario_by_email(
            session=session,
            email=entrada.email,
        )

        # Si el usuario no existe, no hacemos nada para evitar revelar información sobre la existencia de usuarios
        if not usuario:
            request.state.usuario = None
            request.state.nom_sistema = None
            return

        # Recuperamos los datos del sistema
        nom_sistema = await valor_parametro(
            session, cod_param=1, valor_por_defecto="seedGen app"
        )

        request.state.usuario = usuario
        request.state.nom_sistema = nom_sistema

    async def validate() -> None:
        pass

    async def process() -> ProcessResult:
        usuario = request.state.usuario
        nom_sistema = request.state.nom_sistema

        result_persist = {}

        result_respond = DATA_MENSAJE_EXITO

        # Si el usuario no existe, no hacemos nada para evitar revelar información sobre la existencia de usuarios
        if not usuario:
            return ProcessResult(
                persist=result_persist,
                respond=result_respond,
            )

        pin_data = generar_pin_recuperacion()
        await guardar_pin_recuperacion(
            session=session,
            usuario=usuario,
            pin_hash=pin_data["pin_hash"],
            fecha_expira_pin=pin_data["fecha_expira_pin"],
        )

        html = render_olvido_clave_email(
            nom_sistema=nom_sistema,
            pin_digits=list(pin_data["pin"]),
            fecha_expira=formatea_fecha_hora_local_al_minuto(
                pin_data["fecha_expira_pin"]
            ),
        )

        await envia_email(
            to_email=usuario.email,
            subject="Recuperación de contraseña - seedGen",
            text_body=f"El pin de recuperación es {pin_data['pin']} y expira a las {formatea_fecha_hora_local_al_minuto(pin_data['fecha_expira_pin'])}. Si no solicitaste este correo, puedes ignorarlo.",
            html_body=html,
        )

        # Devolvemos el mensaje de éxito al usuario, independientemente de si el correo electrónico existe o no en la base de datos.
        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        pass

    async def respond(result: ProcessResult) -> OlvidoClaveResponse:
        return OlvidoClaveResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
