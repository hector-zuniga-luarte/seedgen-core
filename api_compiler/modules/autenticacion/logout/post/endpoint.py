from fastapi import APIRouter
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials
from fastapi import Request
from fastapi import status

from app.core.errors.error_raise import raise_seedgen_error
from app.core.foundation.services.token_blacklist import agregar_a_blacklist
from app.core.transport.dependencies.payload import dependencia_payload
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES
from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.execution.process_result import ProcessResult
from app.core.security.jwt.token_manager import bearer_scheme
from app.core.framework.routing.endpoint_route import EndpointRoute

from .schemas import LogoutResponse

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Cerrar sesión de manera segura."
DESCRIPTION = (
    "Cierra la sesión dando de baja el token respectivo agregándolo a la blacklist."
)

router = APIRouter()


@router.post(
    ROUTE,
    response_model=LogoutResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **LogoutResponse.openapi_response(),
        },
    },
)
@seedgen()
async def logout(
    request: Request,
    token: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    auth: dict = Depends(dependencia_payload(PREFIX_ROUTE)),
) -> LogoutResponse:

    async def init() -> None:
        pass

    async def validate() -> None:
        expiracion = auth["exp"]

        if not expiracion:
            raise_seedgen_error(
                cod_http=status.HTTP_400_BAD_REQUEST,
                mensaje="Token inválido o sin expiración.",
                mensaje_tecnico="El token recibido no tiene fecha de expiración o es inválido.",
            )

    async def process() -> ProcessResult:
        result_persist = {
            "token_credentials": token.credentials,
        }

        result_respond = {
            "id_usuario": auth["id_usuario"],
            "email": auth["email"],
        }

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        await agregar_a_blacklist(result.persist["token_credentials"], auth["exp"])

    async def respond(result: ProcessResult) -> LogoutResponse:
        return LogoutResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
