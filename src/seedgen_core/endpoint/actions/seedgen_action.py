from dataclasses import dataclass

from seedgen_core.endpoint.context.execution_context import ExecutionContext
from seedgen_core.foundation.data.seedgen_data import SeedGenData


@dataclass
class SeedGenAction(SeedGenData):
    action_id: str
    execution_context: ExecutionContext | None = None
