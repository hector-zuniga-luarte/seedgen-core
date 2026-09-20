from fastapi import APIRouter
from fastapi import status
from fastapi import Depends
from fastapi import Request

# Importa el error base centralizado que normaliza la forma en que se devuelven los errores
from seedgen_core.endpoint.errors.raise_seedgen_error import raise_seedgen_error

# Decorador que agrega control estándar (logs, validación, manejo de excepciones, etc.)
from seedgen_core.execution.manager.seedgen_endpoint_execution_manager import seedgen

# Decorador que asegura que el endpoint tarde al menos cierta cantidad de tiempo en responder. Útil para evitar ataques de timing.
from seedgen_core.execution.endpoint.at_least import at_least

# Factory que orquesta el IVPPR processing model
from seedgen_core.execution.endpoint.seedgen_endpoint import seedgen_execute

# Clase de retorno de process() que es usada por persist() de manera opcional y respond() de manera obligatoria
from seedgen_core.execution.endpoint.process_result import ProcessResult

# Dependencia para validar/inyectar payload de usuario y request
# from app.core.transport.dependencies.payload import dependencia_payload

# Diccionarios de status HTTP para documentación en OpenAPI (respuestas posibles).
from seedgen_core.endpoint.response.types import STANDARD_RESPONSES
from seedgen_core.endpoint.response.types import STANDARD_ERROR_RESPONSES

# Manejo automatizado de la carga de routers y documentación de OpenAPI
from seedgen_core.compiler.routers.endpoint_route import EndpointRoute

# Nota: Las referencias de module deben ser relativas a esa carpeta

# Schemas Pydantic de entrada y salida específicos de este endpoint
from .schemas import SteelyDanRequest
from .schemas import SteelyDanResponse

# Fuente de datos fija para simular recuperación desde otra fuente. Acá las referencias son relativas.
from ..._resources.data import STEELY_DAN_DISCS

# Definición del router y configuración inicial
ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Ejemplo de plantilla con datos de Steely Dan."
DESCRIPTION = "Recibe un JSON con la cantidad de discos a consultar y responde con la información de dichos discos. Solo se consideran los 9 álbumes de estudio."

# Se crea el router con prefijo y tag cargados en el router loader de seedGen
router = APIRouter()


@router.post(
    ROUTE,
    response_model=SteelyDanResponse,
    status_code=SUCCESS_STATUS_CODE,  # Para definir de manera explícita el status de respuesta correcta. Puede ser otro del rando de los 200.
    summary=SUMMARY,  # Título visible en OpenAPI
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,  # Errores estándar
        SUCCESS_STATUS_CODE: {  # Respuesta exitosa con ejemplo directo de la clase. Debe ser idéntico al de status_code.
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **SteelyDanResponse.openapi_response(),
        },
    },
)
@at_least(
    3000
)  # Decorador opcional que asegura que el endpoint tarde al menos cierta cantidad de tiempo en responder. Útil para evitar ataques de timing.
@seedgen()  # Decorador obligatorio del ramework seedGen que asegura logs, trazabilidad y formato unificado de respuesta
async def plantilla_steely_dan(
    entrada: SteelyDanRequest,  # El body del request (validado por Pydantic)
    request: Request,  # El request crudo (para logging y trazabilidad)
    #    payload: dict = Depends(
    #        dependencia_payload(PREFIX_ROUTE)
    #    ),  # Dependencia de autenticación. Ejemplo para este caso. Puede haber otras dependencias. Típicamente para accesar la base de datos.
) -> SteelyDanResponse:  # Se explicita la respuesta de salida.

    # I: Init
    async def init() -> None:
        steely_dan_discs = STEELY_DAN_DISCS  # Se simula la recuperación de datos desde la fuente. En este caso, datos locales.

        request.state.steely_dan_discs = steely_dan_discs

    # --- V: Validate ---
    async def validate() -> None:
        # No retorna nada pues el control de errores lo hace el decorador endpoint_control().
        count = entrada.cantidad
        if count < 1:
            raise_seedgen_error(
                http_status_code=status.HTTP_400_BAD_REQUEST,  # Obligatorio y por defecto en 400, pero puede ser cualquiera del rango de los 400.
                message="Debe solicitar al menos un disco.",
                debug_message="El valor 'cantidad' debe ser un número mayor que 0.",
            )

        if count > len(STEELY_DAN_DISCS):
            raise_seedgen_error(
                http_status_code=status.HTTP_400_BAD_REQUEST,
                message=f"Debe solicitar a lo más {len(STEELY_DAN_DISCS)} discos.",
                debug_message=f"Valor {count} fuera del rango permitido (Entre 1 y {len(STEELY_DAN_DISCS)}).",
            )

    # --- P: Process ---
    async def process() -> ProcessResult:
        # Retorna la clase de respuesta ProcessResult estándar
        steely_dan_discs = request.state.steely_dan_discs

        result_persist = {}

        result_respond = {
            #            "usuario": payload.get("email"),
            "total_discos_solicitados": entrada.cantidad,
            "discos_solicitados": steely_dan_discs[: entrada.cantidad],
        }

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    # --- P: Persist ---
    async def persist(result: ProcessResult) -> None:
        pass  # En este ejemplo no hay nada que persistir.

    # --- R: Respond ---
    async def respond(result: ProcessResult) -> SteelyDanResponse:
        # Debe retornar la clase indicada como diccionario.
        return SteelyDanResponse(**result.respond)

    # Orquestación seedGen (esquema IVPPR)
    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
