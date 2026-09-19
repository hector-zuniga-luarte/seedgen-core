from pydantic import EmailStr

from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse


class CambiarClaveRequest(SeedGenRequest):
    clave_nueva: str

    @classmethod
    def example(cls):
        return cls(clave_nueva="nuevaClave456")


class CambiarClaveResponse(SeedGenResponse):
    id_usuario: int
    email: EmailStr
    mensaje: str

    @classmethod
    def example(cls):
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "id_usuario": 1,
            "email": "admin@seedgen.cl",
            "mensaje": "Se ha cambiado la contraseña correctamente.",
        }
