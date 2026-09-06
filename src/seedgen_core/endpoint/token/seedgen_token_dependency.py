from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi import HTTPException
from fastapi import status
from fastapi.params import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from seedgen_core.configuration.settings_loader import settings
from seedgen_core.endpoint.context.abstract.endpoint_context import EndpointContext

bearer_scheme = HTTPBearer(auto_error=False)


async def get_endpoint_context(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> EndpointContext:

    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no autenticado.",
        )

    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            settings.SEEDGEN_TOKEN_SECRET_KEY,
            algorithms=[settings.SEEDGEN_TOKEN_ALGORITHM],
        )

    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido.",
        ) from e

    endpoint_context_data = payload["endpoint_context"]

    return EndpointContext.from_dict(endpoint_context_data)
