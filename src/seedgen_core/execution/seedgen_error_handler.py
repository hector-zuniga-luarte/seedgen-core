from fastapi import Request
from fastapi.responses import JSONResponse

from seedgen_core.endpoint.errors.seedgen_error import SeedGenError


async def seedgen_error_handler(
    request: Request,
    error: SeedGenError,
):
    """
    Converts a SeedGenError into the HTTP response returned to the client.

    SeedGenError contains the complete error information required by
    seedGen. The handler does not create or interpret that information;
    it only determines which portion may be exposed through HTTP.

    Public error information is always exposed.

    Debug and execution information are exposed only when the endpoint
    execution explicitly enables debug mode.

    The debug decision belongs to the client application and is carried
    through the request by the execution manager.
    """

    # The execution manager stores the client's debug decision in the
    # current Request so the exception handler can retrieve it after
    # the exception propagates through FastAPI.
    debug = getattr(
        request.state,
        "seedgen_debug",
        False,
    )

    # SeedGenError already contains the complete structured error.
    # The handler only selects the representation appropriate for
    # HTTP exposure.
    content = error.to_dict() if debug else error.to_public_dict()

    # The HTTP status code is part of the public error information
    # and therefore comes directly from the SeedGenError.
    return JSONResponse(
        status_code=error.error_public_information.http_status_code,
        content=content,
    )
