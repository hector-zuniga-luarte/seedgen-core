from fastapi import status

from pydantic import BaseModel
from typing import Any

from seedgen_core.endpoint.errors.error_response_model import ErrorResponseModel

#
# Output examples for standard error responses
#
LOGICAL_ERROR_EXAMPLE = {
    "http_status_code": status.HTTP_400_BAD_REQUEST,
    "http_status_description": "HTTP_400_BAD_REQUEST",
    "id_error": "bbee847f-455c-47e3-8fdf-9debb2339e11",
    "error_type": "LOGICAL",
    "message": "Controlled error based on logic programmed in the same application identified by its id (HTTP code may be another more specific in the 400 range).",
}

PYDANTIC_ERROR_EXAMPLE = {
    "detail": [
        {
            "loc": ["body", "records"],
            "msg": "value is not a valid integer",
            "type": "type_error.integer",
        },
        {
            "loc": ["body", "email"],
            "msg": "value is not a valid email address",
            "type": "value_error.email",
        },
        {
            "loc": ["body", "date_released"],
            "msg": "invalid date format",
            "type": "value_error.date",
        },
        {
            "loc": ["body", "quantity"],
            "msg": "ensure this value is greater than or equal to 1",
            "type": "value_error.number.not_ge",
            "ctx": {"limit_value": 1},
        },
    ],
}

TECHNICAL_ERROR_EXAMPLE = {
    "http_status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
    "http_status_description": "HTTP_500_INTERNAL_SERVER_ERROR",
    "id_error": "d65f073f-dd66-44ca-8f57-efaac61b8471",
    "error_type": "TECHNICAL",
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
    status.HTTP_200_OK: {"description": "Successful operation"},
    status.HTTP_201_CREATED: {"description": "Resource created successfully"},
    status.HTTP_202_ACCEPTED: {"description": "Accepted for processing"},
    status.HTTP_203_NON_AUTHORITATIVE_INFORMATION: {
        "description": "Non-authoritative information"
    },
    status.HTTP_204_NO_CONTENT: {"description": "No content"},
    status.HTTP_205_RESET_CONTENT: {"description": "Reset content"},
    status.HTTP_206_PARTIAL_CONTENT: {"description": "Partial content"},
    status.HTTP_207_MULTI_STATUS: {"description": "Multi-status"},
    status.HTTP_208_ALREADY_REPORTED: {"description": "Already reported"},
    status.HTTP_226_IM_USED: {"description": "IM content used"},
}

# Responses estándar de errores que debe tener todo endpoint
STANDARD_ERROR_RESPONSES = {
    status.HTTP_400_BAD_REQUEST: {
        "model": ErrorResponseModel,
        "description": "Application logic error",
        "content": {"application/json": {"example": LOGICAL_ERROR_EXAMPLE}},
    },
    status.HTTP_422_UNPROCESSABLE_ENTITY: {
        "model": ValidationErrorResponse,
        "description": "Data validation error (Pydantic validation)",
        "content": {"application/json": {"example": PYDANTIC_ERROR_EXAMPLE}},
    },
    status.HTTP_500_INTERNAL_SERVER_ERROR: {
        "model": ErrorResponseModel,
        "description": "Internal server error",
        "content": {"application/json": {"example": TECHNICAL_ERROR_EXAMPLE}},
    },
}
