from seedgen_core.endpoint.actions.action_information import ActionInformation
from seedgen_core.endpoint.context.execution_context import ExecutionContext


class SeedGenAction:

    def __init__(
        self,
        action_information: ActionInformation,
        execution_context: ExecutionContext | None = None,
    ):
        self.action_information = action_information
        self.execution_context = execution_context

    def to_dict(self):
        return {
            "action_information": self.action_information.to_dict(),
            "execution_context": (
                self.execution_context.to_dict()
                if self.execution_context is not None
                else None
            ),
        }
