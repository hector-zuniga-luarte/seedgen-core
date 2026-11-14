from fastapi import Depends
from fastapi.security import HTTPBearer

from seedgen_core.endpoint.context.loaded.endpoint_context import EndpointContext
from seedgen_core.endpoint.errors.raise_technical_seedgen_error import (
    raise_technical_seedgen_error,
)
from seedgen_core.endpoint.errors.seedgen_error import SeedGenError
from seedgen_core.endpoint.token.seedgen_token_dependency import (
    get_authenticated_token_payload,
)

bearer_scheme = HTTPBearer(auto_error=False)


async def get_endpoint_context(
    payload: dict = Depends(get_authenticated_token_payload),
) -> EndpointContext:
    """
    Resolves the EndpointContext from the authenticated token payload.
    """

    try:
        return EndpointContext.from_dict(payload["endpoint_context"])

    except SeedGenError:
        raise

    except Exception as exc:
        raise_technical_seedgen_error(exc)
