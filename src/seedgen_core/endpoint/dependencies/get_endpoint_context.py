from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.security import HTTPBearer

from seedgen_core.endpoint.context.loaded.endpoint_context import EndpointContext
from seedgen_core.endpoint.errors.raise_seedgen_error import (
    raise_seedgen_error,
)
from seedgen_core.endpoint.token.seedgen_token_validator import (
    SeedGenTokenValidator,
)

bearer_scheme = HTTPBearer(auto_error=False)


async def get_endpoint_context(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> EndpointContext:

    if credentials is None:
        raise_seedgen_error(
            http_status_code=401,
            message="Authentication required.",
            debug_message="Bearer authentication credentials were not provided.",
        )

    payload = SeedGenTokenValidator().validate(credentials.credentials)

    context_data = payload["endpoint_context"]

    if not isinstance(context_data.get("identity"), dict):
        raise_seedgen_error(
            http_status_code=401,
            message="Invalid authentication context.",
            debug_message="JWT endpoint_context must contain an identity dictionary.",
        )

    return EndpointContext.from_dict(context_data)
