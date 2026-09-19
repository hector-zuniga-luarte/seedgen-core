from fastapi import APIRouter
from fastapi import Depends
from fastapi import Request
from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.persistence.db.database import get_db_session
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.framework.execution.process_result import ProcessResult
from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.transport.dependencies.payload import dependencia_payload
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.framework.routing.endpoint_route import EndpointRoute

from .schemas import MenuUsuarioResponse
from .._resources.services import construir_menu_usuario

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Obtiene el menú del usuario conectado."
DESCRIPTION = "Devuelve el menú completo del usuario autenticado de acuerdo a su perfil configurado."

router = APIRouter()


@router.get(
    ROUTE,
    response_model=MenuUsuarioResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **MenuUsuarioResponse.openapi_response(),
        },
    },
)
@seedgen()
async def menu_usuario(
    request: Request,
    auth: dict = Depends(dependencia_payload(PREFIX_ROUTE)),
    session: AsyncSession = Depends(get_db_session),
) -> MenuUsuarioResponse:

    async def init() -> None:
        pass

    async def validate() -> None:
        # No validaciones aún (después vendrá perfil, permisos, etc.)
        pass

    async def process() -> ProcessResult:
        result_persist = {}

        result_respond = await construir_menu_usuario(
            session=session,
            id_perfil=auth["id_perfil"],
        )

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        pass

    async def respond(result: ProcessResult) -> MenuUsuarioResponse:
        return MenuUsuarioResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
