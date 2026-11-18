from datetime import datetime, timezone
from fastapi import Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.requests import Request

from seedgen_core.endpoint.token.seedgen_token_revocation import (
    SeedGenTokenRevocation,
)
from seedgen_core.endpoint.token.seedgen_token_blacklist import (
    SeedGenTokenBlacklist,
)
from seedgen_core.endpoint.context.loaded.endpoint_context import EndpointContext
from seedgen_core.endpoint.errors.raise_seedgen_error import raise_seedgen_error
from seedgen_core.endpoint.errors.raise_technical_seedgen_error import (
    raise_technical_seedgen_error,
)
from seedgen_core.endpoint.errors.seedgen_error import SeedGenError
from seedgen_core.endpoint.token.seedgen_token_validator import (
    SeedGenTokenValidator,
)

bearer_scheme = HTTPBearer(auto_error=False)


def get_token_blacklist(request: Request) -> SeedGenTokenBlacklist:
    return request.app.state.token_blacklist


async def get_authenticated_token_payload(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    token_blacklist: SeedGenTokenBlacklist = Depends(get_token_blacklist),
) -> dict:
    """
    Validates the authentication token and checks its revocation status.
    """
    if credentials is None:
        raise_seedgen_error(
            http_status_code=status.HTTP_401_UNAUTHORIZED,
            message="Invalid credentials.",
            debug_message=(
                "No HTTPAuthorizationCredentials provided by dependency "
                "of a Bearer token."
            ),
        )

    try:
        payload = SeedGenTokenValidator().validate(
            token=credentials.credentials,
            expected_purpose="authentication",
        )

        if await token_blacklist.is_revoked(payload["jti"]):
            raise_seedgen_error(
                http_status_code=status.HTTP_401_UNAUTHORIZED,
                message="Invalid credentials.",
                debug_message="The authentication token has been revoked.",
            )

        return payload

    except SeedGenError:
        raise

    except Exception as exc:
        raise_technical_seedgen_error(exc)


async def get_token_revocation(
    payload: dict = Depends(get_authenticated_token_payload),
) -> SeedGenTokenRevocation:
    """
    Resolves the token data required for revocation.
    """

    return SeedGenTokenRevocation(
        jti=payload["jti"],
        expires_at=datetime.fromtimestamp(
            payload["exp"],
            tz=timezone.utc,
        ),
    )
