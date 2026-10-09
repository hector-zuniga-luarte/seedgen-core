from pydantic import BaseModel
from typing import Any

from seedgen_core.endpoint.errors.error_response_model import ErrorResponseModel

#
# Output examples for standard error responses
#
LOGIC_ERROR_EXAMPLE = {
    "http_status_code": 400,
    "http_status_description": "HTTP_400_BAD_REQUEST",
    "id_error": "bbee847f-455c-47e3-8fdf-9debb2339e11",
    "error_type": "Logic error in the application",
    "message": "Controlled error based on logic programmed in the same application identified by its id (HTTP code may be another more specific in the 400 range).",
}

PYDANTIC_ERROR_EXAMPLE = {
    "http_status_code": 422,
    "http_status_description": "HTTP_422_UNPROCESSABLE_ENTITY",
    "error_type": "Data validation error",
    "message": "The provided data is not valid.",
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
    "http_status_code": 500,
    "http_status_description": "HTTP_500_INTERNAL_SERVER_ERROR",
    "id_error": "d65f073f-dd66-44ca-8f57-efaac61b8471",
    "error_type": "Internal server error",
    "message": "Internal server error occurred. Please contact the administrator providing the error ID for further investigation.",
}


#
# Classes for Pydantic validation of standard error responses. These classes are used to validate the structure of error responses in the API.
#
class ValidationErrorItem(BaseModel):
    loc: list[Any]
    msg: str
    type: str


class ValidationErrorResponse(BaseModel):
    detail: list[ValidationErrorItem]


#
# Successful responses that can be used in any endpoint. These are standard responses for successful operations.
#
STANDARD_RESPONSES = {
    200: {"description": "Successful operation"},
    201: {"description": "Resource created successfully"},
    202: {"description": "Accepted for processing"},
    203: {"description": "Non-authoritative information"},
    204: {"description": "No content"},
    205: {"description": "Reset content"},
    206: {"description": "Partial content"},
    207: {"description": "Multi-status"},
    208: {"description": "Already reported"},
    226: {"description": "IM content used"},
}

# Responses estándar de errores que debe tener todo endpoint
STANDARD_ERROR_RESPONSES = {
    400: {
        "model": ErrorResponseModel,
        "description": "Application logic error",
        "content": {"application/json": {"example": LOGIC_ERROR_EXAMPLE}},
    },
    422: {
        "model": ValidationErrorResponse,
        "description": "Data validation error (Pydantic validation)",
        "content": {"application/json": {"example": PYDANTIC_ERROR_EXAMPLE}},
    },
    500: {
        "model": ErrorResponseModel,
        "description": "Internal server error",
        "content": {"application/json": {"example": TECHNICAL_ERROR_EXAMPLE}},
    },
}
