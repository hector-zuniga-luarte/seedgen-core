from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse


class RestablecerClaveRequest(SeedGenRequest):
    token_recuperacion: str
    nueva_clave: str


class RestablecerClaveResponse(SeedGenResponse):
    mensaje: str

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "mensaje": "La contraseña se ha restablecido correctamente.",
        }
