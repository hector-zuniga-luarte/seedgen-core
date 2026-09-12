import inspect

from seedgen_core.endpoint.errors.datatypes import ErrorType
from seedgen_core.endpoint.errors.seedgen_error import SeedGenError


def raise_seedgen_error(
    http_status_code: int,
    message: str,
    debug_message: str,
) -> None:

    frame = inspect.currentframe()

    if frame:
        frame = frame.f_back

    raise SeedGenError(
        http_status_code=http_status_code,
        message=message,
        error_type=ErrorType.LOGICAL,
        debug_message=debug_message,
        frame=frame,
    )
