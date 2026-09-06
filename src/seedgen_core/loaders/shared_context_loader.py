from abc import ABC
from abc import abstractmethod

from seedgen_core.endpoint.context.abstract.shared_context import SharedContext


class SharedContextLoader(ABC):

    @abstractmethod
    async def load(self) -> SharedContext: ...
