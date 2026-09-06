import asyncio
import json
import uuid

from seedgen_core.endpoint.context.execution_context import ExecutionContext
from seedgen_core.endpoint.context.built_in.request_context import RequestContext
from seedgen_core.endpoint.context.built_in.technical_context import TechnicalContext
from seedgen_core.endpoint.errors.seedgen_error import SeedGenError
from seedgen_core.endpoint.errors.error_public_information import (
    ErrorPublicInformation,
)
from seedgen_core.endpoint.errors.error_debug_information import (
    ErrorDebugInformation,
)

from api_test.connectors.seedgen_api.shared_context_loader import (
    SeedGenApiSharedContextLoader,
)
from api_test.connectors.seedgen_api.endpoint_context_loader import (
    SeedGenApiEndpointContextLoader,
)


async def main():

    # ---------------------------------------------------------
    # Public Information
    # ---------------------------------------------------------

    error_public_information = ErrorPublicInformation(
        http_status_code=404,
        http_status_description="HTTP_404_NOT_FOUND",
        error_id=str(uuid.uuid4()),
        error_type="Error HTTP",
        message="Not Found",
    )

    # ---------------------------------------------------------
    # Debug Information
    # ---------------------------------------------------------

    error_debug_information = ErrorDebugInformation(
        debug_message="Excepción HTTP.",
        debug_detail={
            "detail": "Not Found",
        },
        origin="/redocs",
        file="app/main.py",
        line=122,
        full_file_path=("C:/software/proyectos/seedgen/seedgen-api/app/main.py"),
        execution_stack=[
            {
                "nivel": 4,
                "archivo": "app/modules/autenticacion/login/post/endpoint.py",
                "modulo": "app.modules.autenticacion.login.post.endpoint",
                "funcion": "init",
                "linea": 102,
                "instruccion": "cod_unidad_organizacional=usuario.cod_unidad_organizacional,",
            },
            {
                "nivel": 3,
                "archivo": "app/core/framework/execution/seedgen_endpoint.py",
                "modulo": "app.core.framework.execution.seedgen_endpoint",
                "funcion": "seedgen_execute",
                "linea": 67,
                "instruccion": "await init()",
            },
            {
                "nivel": 2,
                "archivo": "app/modules/autenticacion/login/post/endpoint.py",
                "modulo": "app.modules.autenticacion.login.post.endpoint",
                "funcion": "login",
                "linea": 295,
                "instruccion": "return await seedgen_execute(",
            },
            {
                "nivel": 1,
                "archivo": "app/core/framework/decorators/endpoint_control.py",
                "modulo": "app.core.framework.decorators.endpoint_control",
                "funcion": "wrapper",
                "linea": 103,
                "instruccion": "result = await func(*args, **kwargs)",
            },
        ],
    )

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

    # ---------------------------------------------------------
    # SeedGen Error
    # ---------------------------------------------------------

    error = SeedGenError(
        error_public_information=error_public_information,
        error_debug_information=error_debug_information,
        execution_context=execution_context,
    )

    # ---------------------------------------------------------
    # Export
    # ---------------------------------------------------------

    data = error.to_public_dict()

    print(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    asyncio.run(main())
