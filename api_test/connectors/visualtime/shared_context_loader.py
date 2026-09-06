from seedgen_core.endpoint.context.abstract.shared_context import SharedContext
from seedgen_core.loaders.shared_context_loader import SharedContextLoader


class VisualTimeSharedContextLoader(SharedContextLoader):

    async def load(self) -> SharedContext:
        return SharedContext(
            data={
                "core": {
                    "life",
                }
            }
        )
