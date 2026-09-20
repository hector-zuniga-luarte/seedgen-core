from pydantic import BaseModel


# Modelo Pydantic para documentar los errores en OpenAPI. Es un modelo idéntico a la clase funcional SeedGenError
# para solo los campos que se ven.
class ErrorResponseModel(BaseModel):
    http_status_code: int
    http_status_description: str
    error_id: str
    error_type: str
    message: str
