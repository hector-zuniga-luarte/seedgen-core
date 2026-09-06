import asyncio
import json

from seedgen_core.endpoint.context.abstract import endpoint_context
from seedgen_core.endpoint.context.built_in.request_context import RequestContext
from seedgen_core.endpoint.context.built_in.technical_context import TechnicalContext
from seedgen_core.endpoint.context.execution_context import ExecutionContext

from api_test.connectors.seedgen_api.shared_context_loader import (
    SeedGenApiSharedContextLoader,
)
from api_test.connectors.seedgen_api.endpoint_context_loader import (
    SeedGenApiEndpointContextLoader,
)


async def main():

    # Simula el request recibido desde FastAPI.
    request = {
        "method": "POST",
        "path": "/autenticacion/login",
        "url": "http://localhost:8001/autenticacion/login",
        "query_params": {},
        "path_params": {},
        "body": {
            "email": "admin@seedgen.cl",
            "clave": "***********",
        },
    }

    # ---------------------------------------------------------
    # Security
    # ---------------------------------------------------------

    endpoint_loader = SeedGenApiEndpointContextLoader()
    endpoint_context = await endpoint_loader.load()

    # ---------------------------------------------------------
    # Scope
    # ---------------------------------------------------------

    shared_loader = SeedGenApiSharedContextLoader()
    shared_context = await shared_loader.load()

    # ---------------------------------------------------------
    # Request
    # ---------------------------------------------------------

    request_context = RequestContext.snapshot(request)

    # ---------------------------------------------------------
    # Technical - inicio
    # ---------------------------------------------------------

    technical_context = TechnicalContext()
    technical_context.init()

    # Simula ejecución del endpoint.
    await asyncio.sleep(1.5)

    # ---------------------------------------------------------
    # Technical - final
    # ---------------------------------------------------------

    technical_context.snapshot(request)

    # ---------------------------------------------------------
    # Execution Context
    # ---------------------------------------------------------

    execution_context = ExecutionContext(
        endpoint_context=endpoint_context,
        shared_context=shared_context,
        request_context=request_context,
        technical_context=technical_context,
    )

    data = execution_context.to_dict()

    print(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    asyncio.run(main())
