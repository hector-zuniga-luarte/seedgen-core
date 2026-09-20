from pydantic import BaseModel
from typing import Any

from seedgen_core.endpoint.errors.error_response_model import ErrorResponseModel

# ============================================================
# Ejemplos de salida
# ============================================================

LOGIC_ERROR_EXAMPLE = {
    "cod_http": 400,
    "descrip_http": "HTTP_400_BAD_REQUEST",
    "id_error": "bbee847f-455c-47e3-8fdf-9debb2339e11",
    "tipo_error": "Error de lógica de la aplicación",
    "mensaje_error": "Error controlado en base a lógica programada en la misma aplicación identificado por su id (Código HTTP puede ser otro más específico en el rango de los 400).",
}

PYDANTIC_ERROR_EXAMPLE = {
    "cod_http": 422,
    "descrip_http": "HTTP_422_UNPROCESSABLE_ENTITY",
    "tipo_error": "Error de validación de datos de entrada",
    "mensaje_error": "Los datos proporcionados no son válidos.",
    "detail": [
        {
            "loc": ["body", "discos"],
            "msg": "value is not a valid integer",
            "type": "type_error.integer",
        },
        {
            "loc": ["body", "email"],
            "msg": "value is not a valid email address",
            "type": "value_error.email",
        },
        {
            "loc": ["body", "fecha"],
            "msg": "invalid date format",
            "type": "value_error.date",
        },
        {
            "loc": ["body", "cantidad"],
            "msg": "ensure this value is greater than or equal to 1",
            "type": "value_error.number.not_ge",
            "ctx": {"limit_value": 1},
        },
    ],
}

TECHNICAL_ERROR_EXAMPLE = {
    "cod_http": 500,
    "descrip_http": "HTTP_500_INTERNAL_SERVER_ERROR",
    "id_error": "d65f073f-dd66-44ca-8f57-efaac61b8471",
    "tipo_error": "Error técnico de la aplicación",
    "mensaje_error": "Error interno en el servidor. Contactar a un administrador informando el identificador del error (id_error).",
}

# ============================================================
# Clases para describir validaciones Pydantic
# ============================================================


class ValidationErrorItem(BaseModel):
    loc: list[Any]
    msg: str
    type: str


class ValidationErrorResponse(BaseModel):
    detail: list[ValidationErrorItem]


# Responses estándar exitosos para endpoints
STANDARD_RESPONSES = {
    200: {"description": "Respuesta exitosa"},
    201: {"description": "Creación de recurso exitosa"},
    202: {"description": "Aceptado para procesamiento"},
    203: {"description": "Información no autoritativa"},
    204: {"description": "Sin contenido"},
    205: {"description": "Restablecer contenido"},
    206: {"description": "Contenido parcial"},
    207: {"description": "Multi-estado (Multi-Status)"},
    208: {"description": "Ya reportado"},
    226: {"description": "Contenido IM usado (IM Used)"},
}

# Responses estándar de errores que debe tener todo endpoint
STANDARD_ERROR_RESPONSES = {
    400: {
        "model": ErrorResponseModel,
        "description": "Error de lógica de la aplicación",
        "content": {"application/json": {"example": LOGIC_ERROR_EXAMPLE}},
    },
    422: {
        "model": ValidationErrorResponse,
        "description": "Error de validación de datos de entrada en base a Pydantic",
        "content": {"application/json": {"example": PYDANTIC_ERROR_EXAMPLE}},
    },
    500: {
        "model": ErrorResponseModel,
        "description": "Error interno del servidor",
        "content": {"application/json": {"example": TECHNICAL_ERROR_EXAMPLE}},
    },
}
