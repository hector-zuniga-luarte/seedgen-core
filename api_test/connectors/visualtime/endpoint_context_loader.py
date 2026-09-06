from seedgen_core.endpoint.context.abstract.endpoint_context import EndpointContext
from seedgen_core.loaders.endpoint_context_loader import (
    EndpointContextLoader,
)


class VisualTimeEndpointContextLoader(EndpointContextLoader):

    async def load(self) -> EndpointContext:

        return EndpointContext(
            identity={
                "user": 1017,
                "email": "suscriptor@visualtime.cl",
                "company": 1,
                "profile": "suscr",
            },
            client={
                "system": "visualtime",
                "environment": "dev",
            },
        )
