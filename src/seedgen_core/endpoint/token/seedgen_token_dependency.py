from fastapi import Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from seedgen_core.configuration.settings_loader import settings
from seedgen_core.endpoint.context.loaded.endpoint_context import EndpointContext
from seedgen_core.endpoint.errors.raise_seedgen_error import raise_seedgen_error
from seedgen_core.endpoint.errors.raise_technical_seedgen_error import (
    raise_technical_seedgen_error,
)

bearer_scheme = HTTPBearer(auto_error=False)


async def get_endpoint_context(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> EndpointContext:
    """
    Resolves the EndpointContext from the authenticated request.

    The dependency is responsible only for authentication and for
    loading the execution context carried by the JWT.

    Authentication failures are expected logical errors and are
    returned as public 401 responses.

    Unexpected failures during token processing are converted into
    technical SeedGen errors so they follow the same error contract
    as failures occurring during endpoint execution.
    """

    # HTTPBearer does not raise an exception when auto_error is
    # disabled. A missing Authorization header therefore reaches
    # this point as None and must be handled explicitly.
    if credentials is None:
        raise_seedgen_error(
            http_status_code=status.HTTP_401_UNAUTHORIZED,
            message="Invalid credentials.",
            debug_message=(
                "No HTTPAuthorizationCredentials provided by dependency of a Bearer token."
            ),
        )

    token = credentials.credentials

    try:
        # The JWT is decoded using the application's configured
        # secret and algorithm. jose validates the token signature
        # and standard claims such as expiration during decoding.
        payload = jwt.decode(
            token,
            settings.SEEDGEN_TOKEN_SECRET_KEY,
            algorithms=[settings.SEEDGEN_TOKEN_ALGORITHM],
        )

        # The EndpointContext is part of the token payload and is
        # reconstructed into the strongly typed runtime object used
        # by the endpoint execution mechanism.
        endpoint_context_data = payload["endpoint_context"]

        return EndpointContext.from_dict(endpoint_context_data)

    except JWTError as exc:
        # Invalid, expired, or otherwise unverifiable tokens are
        # expected authentication failures. Their technical cause
        # must not be exposed to the client.
        raise_seedgen_error(
            http_status_code=status.HTTP_401_UNAUTHORIZED,
            message="Invalid credentials.",
            debug_message="The authentication token is invalid or has expired.",
        )

    except Exception as exc:
        # Any unexpected failure while processing authentication is
        # a technical error. It is converted to the standard
        # SeedGen technical error contract.
        raise_technical_seedgen_error(exc)
