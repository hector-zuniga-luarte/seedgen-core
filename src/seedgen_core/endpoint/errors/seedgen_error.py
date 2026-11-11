import uuid
from pathlib import Path
from types import FrameType
from typing import Any

from seedgen_core.endpoint.errors.datatypes import ErrorType
from seedgen_core.endpoint.errors.error_debug_information import ErrorDebugInformation
from seedgen_core.endpoint.errors.error_public_information import ErrorPublicInformation
from seedgen_core.execution.security.filter_sensitive_data import filter_sensitive_data
from seedgen_core.foundation.utils.http_status import get_http_status_name


class SeedGenError(Exception):

    def __init__(
        self,
        http_status_code: int,
        message: str,
        error_type: ErrorType,
        debug_message: str,
        debug_detail: Any | None = None,
        frame: FrameType | None = None,
        exception_stack: list[Any] | None = None,
    ):
        if frame is not None:
            file_path = Path(frame.f_code.co_filename).resolve()

            file = file_path.name
            line = frame.f_lineno
            full_file_path = file_path.as_posix()
        else:
            file = None
            line = None
            full_file_path = None

        error_public_information = ErrorPublicInformation(
            http_status_code=http_status_code,
            http_status_description=get_http_status_name(http_status_code),
            error_id=str(uuid.uuid4()),
            error_type=error_type,
            message=message,
        )

        error_debug_information = ErrorDebugInformation(
            debug_message=debug_message,
            debug_detail=debug_detail,
            file=file,
            line=line,
            full_file_path=full_file_path,
            exception_stack=exception_stack,
        )

        super().__init__(message)

        self.error_public_information = error_public_information
        self.error_debug_information = error_debug_information
        self.execution_context = None

    def to_dict(self):
        return filter_sensitive_data(
            {
                "error_public_information": self.error_public_information.to_dict(),
                "error_debug_information": self.error_debug_information.to_dict(),
                "execution_context": (
                    self.execution_context.to_dict()
                    if self.execution_context is not None
                    else None
                ),
            }
        )

    def to_public_dict(self):
        return self.error_public_information.to_dict()
