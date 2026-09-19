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
from app.core.framework.execution.sqlalchemy_scoped_by import select_scoped_by
from app.core.framework.execution.sqlalchemy_scoped_by import exists_scoped_by

from app.objects.usuario.model import UsuarioModel
from app.objects.perfil.model import PerfilModel
from app.objects.entidad.model import EntidadModel
from app.objects._resources.canonical import exists_exclude


from .._resources.schemas import UsuarioSchema
from .schemas import CrearUsuarioRequest
from .schemas import CrearUsuarioResponse

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_201_CREATED
SUMMARY = (
    "Crear un nuevo usuario del sistema asociado a la entidad del usuario autenticado."
)
DESCRIPTION = "Crea un nuevo usuario asociado a la misma entidad del usuario autenticado. El nuevo usuario queda habilitado para utilizar el proceso de recuperación de contraseña con el fin de establecer su contraseña inicial."

router = APIRouter()


@router.post(
    ROUTE,
    response_model=CrearUsuarioResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **CrearUsuarioResponse.openapi_response(),
        },
    },
)
@scoped_by("entidad")
@seedgen()
async def crear_usuario(
    entrada: CrearUsuarioRequest,
    request: Request,
    payload: dict = Depends(dependencia_payload(PREFIX_ROUTE)),
    session: AsyncSession = Depends(get_db_session),
) -> CrearUsuarioResponse:

    async def init() -> None:
        entidad = await get_model_instance_scoped_by(
            session=session,
            model=EntidadModel,
            cod_entidad=entrada.cod_entidad,
        )

        if not entidad:
            raise_seedgen_error(
                cod_http=status.HTTP_400_BAD_REQUEST,
                mensaje="La entidad del usuario a crear no es correcta.",
                mensaje_tecnico=f"La entidad de usuario indicado cod_entidad={entrada.cod_entidad} a crear no es válida o no pertenece al contexto de ejecución del usuario autenticado.",
            )

        perfil = await get_model_instance_scoped_by(
            session=session,
            model=PerfilModel,
            id_perfil=entrada.id_perfil,
        )

        if not perfil:
            raise_seedgen_error(
                cod_http=status.HTTP_400_BAD_REQUEST,
                mensaje="El perfil del usuario a crear no es correcto.",
                mensaje_tecnico=f"El perfil de usuario indicado id_perfil={entrada.id_perfil} del usuario a crear no es válido o no pertenece al contexto de ejecución del usuario autenticado.",
            )

        request.state.entidad = entidad
        request.state.perfil = perfil

    async def validate() -> None:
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
            exclude={},
            email=entrada.email,
        )

        if email_en_uso:
            raise_seedgen_error(
                cod_http=status.HTTP_400_BAD_REQUEST,
                mensaje="El correo electrónico ya está registrado.",
                mensaje_tecnico=f"El correo {entrada.email} pertenece a otro usuario.",
            )

    async def process() -> ProcessResult:
        entidad = request.state.entidad
        perfil = request.state.perfil

        usuario = UsuarioModel(
            primer_apellido=entrada.primer_apellido,
            segundo_apellido=entrada.segundo_apellido,
            nom=entrada.nom,
            nom_preferido=entrada.nom_preferido,
            email=entrada.email,
            cod_entidad=entrada.cod_entidad,
            id_perfil=entrada.id_perfil,
            activo=entrada.activo,
            fecha_fin_vig=entrada.fecha_fin_vig,
        )

        usuario_schema = UsuarioSchema(
            id_usuario=0,  # Se completa después del flush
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

        validate_instance(instance=usuario)

        session.add(usuario)

        await session.flush()

        # Luego de activar la acción en la base de datos de genera la clave autoincremental que debemos responder en respond
        result.respond["usuario"].id_usuario = usuario.id_usuario

    async def respond(result: ProcessResult) -> CrearUsuarioResponse:
        return CrearUsuarioResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
