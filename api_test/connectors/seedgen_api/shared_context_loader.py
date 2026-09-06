from seedgen_core.endpoint.context.abstract.shared_context import SharedContext
from seedgen_core.loaders.shared_context_loader import SharedContextLoader


class SeedGenApiSharedContextLoader(SharedContextLoader):

    async def load(self) -> SharedContext:
        return SharedContext(
            data={
                "unidades_organizacionales": {
                    1,
                    2,
                    3,
                }
            }
        )
