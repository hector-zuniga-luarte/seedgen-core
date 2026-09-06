from seedgen_core.endpoint.context.abstract.endpoint_context import EndpointContext
from seedgen_core.loaders.endpoint_context_loader import (
    EndpointContextLoader,
)


class SeedGenApiEndpointContextLoader(EndpointContextLoader):

    async def load(self) -> EndpointContext:

        return EndpointContext(
            identity={
                "id_usuario": 4,
                "email": "admin@seedgen.cl",
                "cod_entidad": 1,
                "nom_entidad": "SeedGen",
                "id_perfil": 1,
                "nom_perfil": "Administrador",
            },
            client={
                "sistema": "seedgen api",
                "ambiente": "desarrollo",
            },
        )
