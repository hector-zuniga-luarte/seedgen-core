import re

from fastapi import APIRouter
from fastapi import status
from fastapi import Depends
from fastapi import Request
from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors.error_raise import raise_seedgen_error
from app.core.framework.decorators.scoped_by import scoped_by
from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.execution.process_result import ProcessResult
from app.core.framework.execution.sqlalchemy_scoped_by import (
    get_model_instance_scoped_by,
)
from app.core.transport.dependencies.payload import dependencia_payload
from app.core.persistence.db.database import get_db_session
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES
from app.core.framework.routing.endpoint_route import EndpointRoute
from app.core.framework.validate.model_instance import validate_instance

from app.objects.usuario.model import UsuarioModel
from app.objects.perfil.model import PerfilModel
from app.objects.entidad.model import EntidadModel
from app.objects._resources.canonical import exists_exclude, get_model_instance

from ..._resources.schemas import UsuarioSchema
from .schemas import EliminarUsuarioResponse

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)

SUCCESS_STATUS_CODE = status.HTTP_200_OK

SUMMARY = "Eliminar un usuario."

DESCRIPTION = (
    "Elimina un usuario perteneciente a la misma entidad del usuario autenticado."
)


router = APIRouter()


@router.delete(
    ROUTE,
    response_model=EliminarUsuarioResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **EliminarUsuarioResponse.openapi_response(),
        },
    },
)
@scoped_by("entidad")
@seedgen()
async def eliminar_usuario(
    id_usuario: int,
    request: Request,
    payload: dict = Depends(dependencia_payload(PREFIX_ROUTE)),
    session: AsyncSession = Depends(get_db_session),
) -> EliminarUsuarioResponse:

    async def init() -> None:
        usuario = await get_model_instance(
            session=session,
            model=UsuarioModel,
            id_usuario=id_usuario,
        )

        if not usuario:
            raise_seedgen_error(
                cod_http=status.HTTP_400_BAD_REQUEST,
                mensaje="El usuario no existe en el sistema.",
                mensaje_tecnico=f"El usuario de ID {id_usuario} no existe en el sistema.",
            )

        existe_usuario = await get_model_instance_scoped_by(
            session=session,
            model=UsuarioModel,
            id_usuario=id_usuario,
        )

        if not existe_usuario:
            raise_seedgen_error(
                cod_http=status.HTTP_400_BAD_REQUEST,
                mensaje="La entidad del usuario a eliminar no es correcta.",
                mensaje_tecnico=f"La entidad cod_entidad={usuario.cod_entidad} del usuario de id={id_usuario} a eliminar no pertenece al contexto de ejecución del usuario autenticado.",
            )

        entidad = await get_model_instance_scoped_by(
            session=session,
            model=EntidadModel,
            cod_entidad=usuario.cod_entidad,
        )

        if not entidad:
            raise_seedgen_error(
                cod_http=status.HTTP_400_BAD_REQUEST,
                mensaje="La entidad del usuario a eliminar no es correcta.",
                mensaje_tecnico=f"La entidad cod_entidad={usuario.cod_entidad} del usuario de id={id_usuario} a eliminar no pertenece al contexto de ejecución del usuario autenticado.",
            )

        perfil = await get_model_instance_scoped_by(
            session=session,
            model=PerfilModel,
            id_perfil=usuario.id_perfil,
        )

        if not perfil:
            raise_seedgen_error(
                cod_http=status.HTTP_400_BAD_REQUEST,
                mensaje="El perfil del usuario a eliminar no es correcto.",
                mensaje_tecnico=f"El perfil de usuario indicado id_perfil={usuario.id_perfil} del usuario de id={id_usuario} a eliminar no es válido o no pertenece al contexto de ejecución del usuario autenticado.",
            )

        request.state.usuario = usuario
        request.state.entidad = entidad
        request.state.perfil = perfil

    async def validate() -> None:
        pass

    async def process() -> ProcessResult:
        usuario = request.state.usuario
        entidad = request.state.entidad
        perfil = request.state.perfil

        usuario_schema = UsuarioSchema(
            id_usuario=usuario.id_usuario,
            email=usuario.email,
            primer_apellido=usuario.primer_apellido,
            segundo_apellido=usuario.segundo_apellido,
            nom=usuario.nom,
            nom_preferido=usuario.nom_preferido,
            id_perfil=perfil.id_perfil,
            nom_perfil=perfil.nom,
            cod_entidad=entidad.cod_entidad,
            nom_entidad=entidad.nom,
            activo=usuario.activo,
            fecha_fin_vig=usuario.fecha_fin_vig,
        )

        result_persist = {
            "usuario": usuario,
        }

        result_respond = {
            "usuario": usuario_schema,
        }

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        usuario = result.persist["usuario"]

        await session.delete(usuario)

        await session.flush()

    async def respond(result: ProcessResult) -> EliminarUsuarioResponse:
        return EliminarUsuarioResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
