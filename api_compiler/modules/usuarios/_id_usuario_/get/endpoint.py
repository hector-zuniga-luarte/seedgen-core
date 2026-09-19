from fastapi import APIRouter
from fastapi import status
from fastapi import Depends
from fastapi import Request
from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors.error_raise import raise_seedgen_error
from app.core.framework.decorators.scoped_by import scoped_by
from app.core.framework.execution.process_result import ProcessResult
from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.execution.sqlalchemy_scoped_by import (
    get_model_instance_scoped_by,
)
from app.core.transport.dependencies.payload import dependencia_payload
from app.core.persistence.db.database import get_db_session
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES
from app.core.framework.routing.endpoint_route import EndpointRoute

from app.objects.usuario.model import UsuarioModel
from app.objects.perfil.model import PerfilModel
from app.objects.entidad.model import EntidadModel
from app.objects._resources.canonical import get_model_instance

from ..._resources.schemas import UsuarioSchema
from .schemas import UsuarioResponse

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Recupera un usuario del sistema de acuerdo a su id la entidad del contexto de ejecución."
DESCRIPTION = "Devuelve al usuario del sistema de acuerdo a su id la entidad del contexto de ejecución."

router = APIRouter()


@router.get(
    ROUTE,
    response_model=UsuarioResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **UsuarioResponse.openapi_response(),
        },
    },
)
@scoped_by("entidad")
@seedgen()
async def obtener_usuario(
    id_usuario: int,
    request: Request,
    payload: dict = Depends(dependencia_payload(PREFIX_ROUTE)),
    session: AsyncSession = Depends(get_db_session),
) -> UsuarioResponse:

    async def init() -> None:

        usuario = await get_model_instance_scoped_by(
            session=session,
            model=UsuarioModel,
            id_usuario=id_usuario,
        )

        if usuario is None:
            raise_seedgen_error(
                cod_http=status.HTTP_404_NOT_FOUND,
                mensaje="El usuario no existe en el sistema.",
                mensaje_tecnico=f"No existe un usuario con id={id_usuario} para el contexto del usuario autenticado.",
            )

        perfil = await get_model_instance(
            session=session,
            model=PerfilModel,
            id_perfil=usuario.id_perfil,
        )

        entidad = await get_model_instance(
            session=session,
            model=EntidadModel,
            cod_entidad=usuario.cod_entidad,
        )

        request.state.usuario = usuario
        request.state.perfil = perfil
        request.state.entidad = entidad

    async def validate() -> None:
        pass

    async def process() -> ProcessResult:
        usuario = request.state.usuario
        entidad = request.state.entidad
        perfil = request.state.perfil

        usuario.nom_entidad = entidad.nom
        usuario.nom_perfil = perfil.nom

        usuario_schema = UsuarioSchema.model_validate(usuario, from_attributes=True)

        result_persist = {}

        result_respond = {
            "usuario": usuario_schema,
        }

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        pass

    async def respond(result: ProcessResult) -> UsuarioResponse:
        return UsuarioResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
