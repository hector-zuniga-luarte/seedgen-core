from fastapi import APIRouter
from fastapi import Depends
from fastapi import Request
from fastapi import status
from starlette import status

from app.core.errors.error_raise import raise_seedgen_error
from app.core.security.jwt.token_manager import generar_token
from app.core.transport.dependencies.payload import dependencia_payload
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.framework.decorators.at_least import at_least
from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES
from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.execution.process_result import ProcessResult
from app.core.security.jwt.token_manager import bearer_scheme
from app.core.framework.routing.endpoint_route import EndpointRoute

from ..._resources.schemas import LoginResponse

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Refrescar un token válido."
DESCRIPTION = "Recibe un refresh token válido y genera un nuevo access token para continuar la sesión sin requerir login nuevamente."

MIN_EXECUTION_TIME_MS = 2_000

router = APIRouter()


@router.post(
    ROUTE,
    response_model=LoginResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            "model": LoginResponse,
            "content": {"application/json": {"example": LoginResponse.example()}},
        },
    },
)
@at_least(MIN_EXECUTION_TIME_MS)
@seedgen()
async def refresh_token(
    request: Request,
    refresh_token: str = Depends(bearer_scheme),
    payload: dict = Depends(dependencia_payload(PREFIX_ROUTE)),
) -> LoginResponse:
    async def init() -> None:
        pass

    async def validate() -> None:
        if not payload:
            raise_seedgen_error(
                cod_http=status.HTTP_400_BAD_REQUEST,
                mensaje="Refresh token inválido.",
                mensaje_tecnico="No se pudo decodificar el JWT de refresh.",
            )

        if payload.get("tipo") != "refresh":
            raise_seedgen_error(
                cod_http=status.HTTP_401_UNAUTHORIZED,
                mensaje="Token inválido para refresh.",
                mensaje_tecnico="Se esperaba un refresh token, se recibió otro tipo de token.",
            )

        request.state.id_usuario = payload.get("id_usuario")
        request.state.email = payload.get("email")

    async def process() -> ProcessResult:
        usuario_id = request.state.id_usuario
        email = request.state.email

        # Sacamos todos los datos del payload actual
        nom_completo = payload.get("nom_completo", "")
        id_perfil = payload.get("id_perfil", 0)
        nom_perfil = payload.get("nom_perfil", "")

        datos_token = {
            "id_usuario": usuario_id,
            "email": email,
            "nom_completo": nom_completo,
            "id_perfil": id_perfil,
            "nom_perfil": nom_perfil,
            "tipo": "access",  # para generar el nuevo access token
        }

        # Generamos nuevo access token
        new_access_token = generar_token(datos_token, tipo="access")

        # Generamos nuevo refresh token con los mismos datos completos
        datos_token["tipo"] = "refresh"
        new_refresh_token = generar_token(datos_token, tipo="refresh")

        result_persist = {}

        result_respond = {
            "autenticado": True,
            "access_token": new_access_token,
            "refresh_token": new_refresh_token,
            "id_usuario": usuario_id,
            "email": email,
            "nom_completo": nom_completo,
            "id_perfil": id_perfil,
            "nom_perfil": nom_perfil,
        }

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        pass

    async def respond(result: ProcessResult) -> LoginResponse:
        return LoginResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
