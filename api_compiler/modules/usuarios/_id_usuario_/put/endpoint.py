import re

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
from app.core.framework.validate.model_instance import validate_instance

from app.objects.usuario.model import UsuarioModel
from app.objects.perfil.model import PerfilModel
from app.objects.entidad.model import EntidadModel
from app.objects._resources.canonical import exists_exclude

from ..._resources.schemas import UsuarioSchema
from .schemas import ModificarUsuarioRequest
from .schemas import ModificarUsuarioResponse

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = (
    "Modifica un usuario del sistema de acuerdo a su id y al contexto de ejecución."
)
DESCRIPTION = "Actualiza la información de un usuario existente de acuerdo a su id y al contexto de ejecución del usuario autenticado."

router = APIRouter()


@router.put(
    ROUTE,
    response_model=ModificarUsuarioResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **ModificarUsuarioResponse.openapi_response(),
        },
    },
)
@scoped_by("entidad")
@seedgen()
async def modificar_usuario(
    id_usuario: int,
    entrada: ModificarUsuarioRequest,
    request: Request,
    payload: dict = Depends(dependencia_payload(PREFIX_ROUTE)),
    session: AsyncSession = Depends(get_db_session),
) -> ModificarUsuarioResponse:

    async def init() -> None:
        usuario = await get_model_instance_scoped_by(
            session=session,
            model=UsuarioModel,
            id_usuario=id_usuario,
        )

        if usuario is None:
            raise_seedgen_error(
                cod_http=status.HTTP_404_NOT_FOUND,
                mensaje="El usuario no existe.",
                mensaje_tecnico=f"No existe un usuario con id={id_usuario} para el contexto del usuario autenticado.",
            )

        # Recuperamos la entidad asociada al usuario persistido.
        # La entidad debe pertenecer al contexto del usuario autenticado.
        entidad = await get_model_instance_scoped_by(
            session=session,
            model=EntidadModel,
            cod_entidad=usuario.cod_entidad,
        )

        if entidad is None:
            raise_seedgen_error(
                cod_http=status.HTTP_404_NOT_FOUND,
                mensaje="El usuario no tiene una entidad válida en el sistema.",
                mensaje_tecnico=f"La entidad cod_entidad={entrada.cod_entidad} del usuario a crear no es válida o no pertenece al contexto de ejecución del usuario autenticado.",
            )

        # Recuperamos el perfil desde el request que es el que puede ser modificado y debemos validar su existencia en el contexto del usuario autenticado.
        perfil = await get_model_instance_scoped_by(
            session=session,
            model=PerfilModel,
            id_perfil=entrada.id_perfil,
        )

        if perfil is None:
            raise_seedgen_error(
                cod_http=status.HTTP_404_NOT_FOUND,
                mensaje="El perfil del usuario no es válido en el sistema.",
                mensaje_tecnico=f"El perfil id_perfil={entrada.id_perfil} del usuario de id={id_usuario} no es válido o no pertenece al contexto de ejecución del usuario autenticado.",
            )

        request.state.usuario = usuario
        request.state.perfil = perfil
        request.state.entidad = entidad

    async def validate() -> None:
        usuario = request.state.usuario
        entidad = request.state.entidad

        if not re.match(entidad.politica_email, entrada.email):
            raise_seedgen_error(
                cod_http=status.HTTP_400_BAD_REQUEST,
                mensaje="El correo electrónico no pertenece a la entidad del usuario.",
                mensaje_tecnico=f"El correo {entrada.email} no cumple la política de correos de la entidad {entidad.nom}.",
            )

        email_en_uso = await exists_exclude(
            session=session,
            model=UsuarioModel,
            exclude={"id_usuario": usuario.id_usuario},
            email=entrada.email,
        )

        if email_en_uso:
            raise_seedgen_error(
                cod_http=status.HTTP_400_BAD_REQUEST,
                mensaje="El correo electrónico ya está registrado.",
                mensaje_tecnico=f"El correo {entrada.email} pertenece a otro usuario.",
            )

    async def process() -> ProcessResult:
        usuario = request.state.usuario
        entidad = request.state.entidad
        perfil = request.state.perfil

        usuario.primer_apellido = entrada.primer_apellido
        usuario.segundo_apellido = entrada.segundo_apellido
        usuario.nom = entrada.nom
        usuario.nom_preferido = entrada.nom_preferido
        usuario.email = entrada.email
        usuario.nom_entidad = entidad.nom
        usuario.id_perfil = entrada.id_perfil
        usuario.nom_perfil = perfil.nom
        usuario.activo = entrada.activo
        usuario.fecha_fin_vig = entrada.fecha_fin_vig

        usuario_schema = UsuarioSchema.model_validate(usuario, from_attributes=True)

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

        validate_instance(instance=usuario)

        await session.flush()

    async def respond(result: ProcessResult) -> ModificarUsuarioResponse:
        return ModificarUsuarioResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
