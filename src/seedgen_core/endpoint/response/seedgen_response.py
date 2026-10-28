from abc import ABC, abstractmethod

from fastapi import status
from pydantic import BaseModel, model_serializer

from seedgen_core.execution.security.filter_sensitive_data import (
    filter_sensitive_data,
)


class SeedGenResponse(BaseModel, ABC):
    http_status_code: int = status.HTTP_200_OK
    http_status_description: str = "HTTP_200_OK"

    @model_serializer(mode="wrap")
    def _serialize_filtered_response(self, handler):
        data = handler(self)

        data = filter_sensitive_data(
            data,
            include_exceptions=True,
        )

        return data

    @classmethod
    @abstractmethod
    def example(cls) -> dict:
        pass

    @classmethod
    def openapi_response(cls):
        return {
            "model": cls,
            "content": {"application/json": {"example": cls.example()}},
        }
