from abc import ABC
from abc import abstractmethod

from seedgen_core.endpoint.context.execution_context import EndpointContext


class EndpointContextLoader(ABC):

    @abstractmethod
    async def load(self) -> EndpointContext: ...
