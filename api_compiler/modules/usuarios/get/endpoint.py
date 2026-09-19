from fastapi import APIRouter
from fastapi import status
from fastapi import Depends
from fastapi import Request
from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.framework.decorators.scoped_by import scoped_by
from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.execution.process_result import ProcessResult
from app.core.framework.execution.sqlalchemy_scoped_by import select_scoped_by
from app.core.transport.dependencies.payload import dependencia_payload
from app.core.persistence.db.database import get_db_session
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES
from app.core.framework.routing.endpoint_route import EndpointRoute

from app.objects.usuario.model import UsuarioModel
from app.objects.perfil.model import PerfilModel
from app.objects.entidad.model import EntidadModel

from .._resources.schemas import UsuarioSchema
from .schemas import ListaUsuariosResponse

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Lista todos los usuarios del sistema de acuerdo a la entidad del contexto de ejecución."
DESCRIPTION = "Devuelve la lista completa de usuarios del sistema de acuerdo a la entidad del contexto de ejecución."

router = APIRouter()


@router.get(
    ROUTE,
    response_model=ListaUsuariosResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **ListaUsuariosResponse.openapi_response(),
        },
    },
)
@scoped_by("entidad")
@seedgen()
async def lista_usuarios(
    request: Request,
    payload: dict = Depends(dependencia_payload(PREFIX_ROUTE)),
    session: AsyncSession = Depends(get_db_session),
) -> ListaUsuariosResponse:

    async def init() -> None:
        stmt = (
            select(
                UsuarioModel.id_usuario,
                UsuarioModel.email,
                UsuarioModel.primer_apellido,
                UsuarioModel.segundo_apellido,
                UsuarioModel.nom,
                UsuarioModel.nom_preferido,
                UsuarioModel.id_perfil,
                PerfilModel.nom.label("nom_perfil"),
                UsuarioModel.cod_entidad,
                EntidadModel.nom.label("nom_entidad"),
                UsuarioModel.activo,
                UsuarioModel.fecha_fin_vig,
            )
            .join(
                PerfilModel,
                PerfilModel.id_perfil == UsuarioModel.id_perfil,
            )
            .join(
                EntidadModel,
                EntidadModel.cod_entidad == UsuarioModel.cod_entidad,
            )
            .order_by(
                UsuarioModel.cod_entidad,
                UsuarioModel.email,
            )
        )

        # Se utiliza select_scoped_by para aplicar el filtro de contexto de ejecución
        result = await select_scoped_by(
            session=session,
            stmt=stmt,
        )

        request.state.result = result

    async def validate() -> None:
        pass

    async def process() -> ProcessResult:
        result = request.state.result

        usuarios = [UsuarioSchema.model_validate(row) for row in result.mappings()]

        result_persist = {}

        result_respond = {
            "usuarios": usuarios,
        }

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        pass

    async def respond(result: ProcessResult) -> ListaUsuariosResponse:
        return ListaUsuariosResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
