from fastapi import APIRouter
from fastapi import Depends
from fastapi import Request
from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors.error_raise import raise_seedgen_error
from app.core.persistence.db.database import get_db_session
from app.core.transport.dependencies.payload import dependencia_payload
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.framework.execution.process_result import ProcessResult
from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.security.passwords.passwords import check_password_policy
from app.core.security.passwords.passwords import generar_clave_hash
from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES
from app.core.framework.routing.endpoint_route import EndpointRoute

from app.objects._resources.canonical import get_model_instance
from app.objects.usuario.model import UsuarioModel

from .schemas import CambiarClaveRequest
from .schemas import CambiarClaveResponse

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Cambiar la contraseña del usuario autenticado."
DESCRIPTION = "Cambia al contraseña al usuario autenticado de acuerdo a la política de seguridad definida."

router = APIRouter()


@router.post(
    ROUTE,
    response_model=CambiarClaveResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **CambiarClaveResponse.openapi_response(),
        },
    },
)
@seedgen()
async def cambiar_clave(
    entrada: CambiarClaveRequest,
    request: Request,
    auth: dict = Depends(dependencia_payload(PREFIX_ROUTE)),
    session: AsyncSession = Depends(get_db_session),
) -> CambiarClaveResponse:

    async def init() -> None:
        usuario = await get_model_instance(
            session=session,
            model=UsuarioModel,
            id_usuario=auth["id_usuario"],
        )

        request.state.usuario = usuario

    async def validate() -> None:
        usuario = request.state.usuario

        if not usuario:
            raise_seedgen_error(
                cod_http=status.HTTP_404_NOT_FOUND,
                mensaje="Usuario no encontrado.",
                mensaje_tecnico=f"No existe usuario con id {auth['id_usuario']}.",
            )

        # Solo se valida nueva clave
        check_password_policy(entrada.clave_nueva)

    async def process() -> ProcessResult:
        usuario = request.state.usuario

        usuario.clave_hash = generar_clave_hash(entrada.clave_nueva)

        result_persist = {}

        result_respond = {
            "id_usuario": usuario.id_usuario,
            "email": usuario.email,
            "mensaje": "Se ha cambiado la contraseña correctamente.",
        }

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        await session.flush()

    async def respond(result: ProcessResult) -> CambiarClaveResponse:
        return CambiarClaveResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
