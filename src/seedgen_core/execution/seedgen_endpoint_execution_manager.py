from functools import wraps
import json
from pathlib import Path

from fastapi import Request

from seedgen_core.endpoint.context import execution_context
from seedgen_core.endpoint.context.execution_context import ExecutionContext
from seedgen_core.endpoint.context.built_in.request_context import RequestContext
from seedgen_core.endpoint.context.built_in.technical_context import TechnicalContext
from seedgen_core.endpoint.context.loaded.endpoint_context import EndpointContext
from seedgen_core.endpoint.errors.raise_technical_seedgen_error import (
    raise_technical_seedgen_error,
)
from seedgen_core.endpoint.errors.seedgen_error import SeedGenError

# TODO:
# Incorporar cuando definamos definitivamente cómo se obtiene la sesión
# desde los argumentos resueltos por FastAPI.
#
# from sqlalchemy.ext.asyncio import AsyncSession

# TODO:
# Incorporar cuando terminemos de definir la participación de SeedGenAction
# en cada etapa de la ejecución.
#
# from seedgen_core.endpoint.action.seedgen_action import SeedGenAction

# TODO:
# Incorporar cuando el manejo centralizado de errores del manager
# esté conectado con SeedGenError.
#
# from seedgen_core.endpoint.errors.seedgen_error import SeedGenError


class SeedGenEndpointExecutionManager:
    """
    Administra la ejecución de un endpoint integrado con seedGen.

    El manager no conoce la lógica de negocio del endpoint.

    Su responsabilidad es administrar la ejecución:

        contexto
        request
        aspectos técnicos
        ejecución
        persistencia
        observabilidad
        respuesta
        errores
    """

    def __init__(self, application_root: Path = Path("app")):
        self.application_root = application_root

    async def execute(
        self,
        func,
        request=None,
        *args,
        **kwargs,
    ):

        if not isinstance(request, Request):
            raise ValueError(
                "seedgen_endpoint_execution_manager: request must be a fastapi.Request provided as a keyword argument."
            )

        # ---------------------------------------------------------
        # Contexto del endpoint
        # ---------------------------------------------------------
        #
        # Si el endpoint utiliza:
        #
        #     endpoint_context: EndpointContext = Depends(...)
        #
        # FastAPI ya resolvió la dependencia antes de llegar aquí.
        #
        # El manager NO decodifica JWT.
        # El manager NO autentica.
        # El manager simplemente recibe el contexto ya construido.
        #
        # En un endpoint público no existirá este argumento,
        # por lo tanto el contexto será None.
        #
        endpoint_context = kwargs.get("endpoint_context")

        if endpoint_context is None:
            endpoint_context = EndpointContext()
        # ---------------------------------------------------------
        # Request
        # ---------------------------------------------------------
        #
        # TODO:
        # Obtener el Request real desde los argumentos resueltos
        # por FastAPI.
        #
        # Por ahora RequestContext.snapshot() sigue siendo nuestra
        # pieza conocida para construir la fotografía del request.
        #
        request_context = await RequestContext.snapshot(request)

        # ---------------------------------------------------------
        # Technical Context - inicio
        # ---------------------------------------------------------
        #
        # TechnicalContext administra la información técnica de
        # esta ejecución.
        #
        # Entre otras cosas:
        #
        # - inicio
        # - término
        # - duración
        # - información técnica de ejecución
        #
        technical_context = TechnicalContext()

        # ---------------------------------------------------------
        # Technical Context - inicio
        # ---------------------------------------------------------
        #
        # Inicializamos la información técnica de la ejecución. Principalmente iniciar el timer.
        #
        technical_context.init()

        # ---------------------------------------------------------
        # Execution Context - contexto inicial
        # ---------------------------------------------------------

        execution_context = ExecutionContext(
            endpoint_context=endpoint_context,
            request_context=request_context,
            technical_context=technical_context,
        )

        try:

            # -----------------------------------------------------
            # Endpoint
            # -----------------------------------------------------

            result = await func(
                request=request,
                *args,
                **kwargs,
            )

            return result

        except SeedGenError:

            raise

        except Exception as exc:

            # -----------------------------------------------------
            # Error
            # -----------------------------------------------------
            #
            # TODO:
            # Convertir la excepción a SeedGenError.
            #
            raise_technical_seedgen_error(
                exc,
                application_root=self.application_root,
            )
        finally:

            # ---------------------------------------------------------
            # Technical Context - final
            # ---------------------------------------------------------
            #
            # Cerramos la medición técnica de la ejecución.
            #
            # Esto debe ocurrir siempre, tanto si el endpoint termina
            # correctamente como si termina con una excepción.
            #
            technical_context.snapshot(request)

            # ---------------------------------------------------------
            # Observabilidad final
            # ---------------------------------------------------------
            #
            # TODO:
            # Registrar la ejecución completa.
            #

            # -----------------------------------------------------
            # Visualización de la ejecución completa para fines de depuración.
            # -----------------------------------------------------
            print(
                json.dumps(
                    execution_context.to_dict(),
                    indent=4,
                    ensure_ascii=False,
                )
            )


def seedgen():
    """
    Integra un endpoint al mecanismo de ejecución de seedGen.

    El decorador es la interfaz semántica pública.

    La complejidad queda encapsulada en
    SeedGenEndpointExecutionManager.
    """

    def decorator(func):

        @wraps(func)
        async def wrapper(*args, **kwargs):

            manager = SeedGenEndpointExecutionManager()

            return await manager.execute(
                func,
                *args,
                **kwargs,
            )

        return wrapper

    return decorator
