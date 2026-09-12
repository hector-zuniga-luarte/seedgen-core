import inspect
from pathlib import Path

from fastapi import status

from seedgen_core.endpoint.errors.exception_stack import build_exception_stack
from seedgen_core.endpoint.errors.seedgen_error import SeedGenError
from seedgen_core.endpoint.errors.datatypes import ErrorType


def raise_technical_seedgen_error(
    ex: Exception,
    application_root: Path = Path("app"),
) -> None:
    """
    Converts an unexpected exception into a technical SeedGenError
    and raises it.
    """
    traceback = ex.__traceback__
    frame = None

    while traceback is not None:
        frame = traceback.tb_frame
        traceback = traceback.tb_next

    if frame is None:
        frame = inspect.currentframe()

    raise SeedGenError(
        http_status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message=(
            "Internal server error. "
            "Please contact an administrator and provide the error ID (error_id) "
            "shown in this response so the error can be identified."
        ),
        debug_message=str(ex),
        error_type=ErrorType.TECHNICAL,
        debug_detail=repr(ex),
        frame=frame,
        exception_stack=build_exception_stack(
            ex,
            application_root=application_root,
        ),
    )
