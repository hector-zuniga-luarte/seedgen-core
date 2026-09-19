from pydantic import EmailStr

from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse


class OlvidoClaveRequest(SeedGenRequest):
    email: EmailStr


class OlvidoClaveResponse(SeedGenResponse):
    mensaje: str

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "mensaje": "Si el e-mail es correcto, recibirás las instrucciones para restablecer tu contraseña.",
        }
