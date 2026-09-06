import json
from datetime import timedelta

from seedgen_core.endpoint.token.seedgen_token_factory import (
    SeedGenTokenFactory,
)
from seedgen_core.endpoint.token.seedgen_token_param import (
    SeedGenTokenParam,
)
from seedgen_core.endpoint.context.abstract.endpoint_context import EndpointContext
from seedgen_core.endpoint.context.abstract.shared_context import SharedContext


def main():

    # ---------------------------------------------------------
    # Endpoint Context
    # ---------------------------------------------------------

    endpoint_context = EndpointContext(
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

    # ---------------------------------------------------------
    # Shared Context
    # ---------------------------------------------------------

    shared_context = SharedContext(
        data={
            "unidades_organizacionales": [1, 2, 3],
        }
    )

    # ---------------------------------------------------------
    # Token Param
    # ---------------------------------------------------------

    param = SeedGenTokenParam(
        endpoint_context=endpoint_context,
        shared_context=shared_context,
        expires_in=timedelta(minutes=15),
    )

    # ---------------------------------------------------------
    # Token Factory
    # ---------------------------------------------------------

    factory = SeedGenTokenFactory()

    token = factory.create(param)

    # ---------------------------------------------------------
    # Resultado
    # ---------------------------------------------------------

    print("\nTOKEN:")
    print(token.token)

    print("\nENDPOINT CONTEXT:")
    print(
        json.dumps(
            token.endpoint_context.to_dict(),
            indent=4,
            ensure_ascii=False,
        )
    )

    print("\nSHARED CONTEXT:")
    print(
        json.dumps(
            token.shared_context.to_dict(),
            indent=4,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
