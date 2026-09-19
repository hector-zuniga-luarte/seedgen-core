from fastapi import APIRouter
from fastapi import Request
from fastapi import status

from app.core.foundation.services.autenticacion import build_password_policy
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES
from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.execution.process_result import ProcessResult
from app.core.framework.routing.endpoint_route import EndpointRoute

from .schemas import PasswordPolicyResponse

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Obtener la política de contraseñas."
DESCRIPTION = "Obtiene la política de seguridad utilizada para validar contraseñas."

router = APIRouter()


@router.get(
    ROUTE,
    response_model=PasswordPolicyResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **PasswordPolicyResponse.openapi_response(),
        },
    },
)
@seedgen()
async def obtener_password_policy(
    request: Request,
):
    async def init() -> None:
        pass

    async def validate() -> None:
        pass

    async def process() -> ProcessResult:
        result_persist = {}

        result_respond = build_password_policy()

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        pass

    async def respond(result: ProcessResult) -> PasswordPolicyResponse:
        return PasswordPolicyResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
