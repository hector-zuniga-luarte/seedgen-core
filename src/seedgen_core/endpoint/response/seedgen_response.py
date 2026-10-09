from abc import ABC
from abc import abstractmethod
from pydantic import BaseModel
from fastapi import status


# Base para todas las respuestas exitosas
class SeedGenResponse(BaseModel, ABC):
    http_status_code: int = status.HTTP_200_OK
    http_status_description: str = "HTTP_200_OK"

    # Cada response debe implementar su ejemplo
    @classmethod
    @abstractmethod
    def example(cls) -> dict:
        pass

    # Método para documentación para OpenAPI
    @classmethod
    def openapi_response(cls):
        return {
            "model": cls,
            "content": {"application/json": {"example": cls.example()}},
        }
