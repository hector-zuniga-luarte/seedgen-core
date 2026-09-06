from seedgen_core.endpoint.errors.error_public_information import ErrorPublicInformation
from seedgen_core.endpoint.errors.error_debug_information import ErrorDebugInformation
from seedgen_core.endpoint.context.execution_context import ExecutionContext


class SeedGenError(Exception):

    def __init__(
        self,
        error_public_information: ErrorPublicInformation,
        error_debug_information: ErrorDebugInformation,
        execution_context: ExecutionContext | None = None,
    ):
        super().__init__(error_public_information.message)

        self.error_public_information = error_public_information
        self.error_debug_information = error_debug_information
        self.execution_context = execution_context

    def to_dict(self):
        return {
            "error_public_information": self.error_public_information.to_dict(),
            "error_debug_information": self.error_debug_information.to_dict(),
            "execution_context": (
                self.execution_context.to_dict()
                if self.execution_context is not None
                else None
            ),
        }

    def to_public_dict(self):
        return self.error_public_information.to_dict()
