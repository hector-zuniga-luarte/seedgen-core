from pydantic import BaseModel
from pydantic import EmailStr

from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse


class ValidarPinRecuperacionRequest(SeedGenRequest):
    email: EmailStr
    pin: str


class ValidarPinRecuperacionResponse(SeedGenResponse):
    token_recuperacion: str

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "token_recuperacion": "eyJhbGciOi...",
        }
