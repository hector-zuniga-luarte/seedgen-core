from app.core.transport.responses.seedgen_response import SeedGenResponse


class LogoutResponse(SeedGenResponse):
    id_usuario: int
    email: str
    mensaje: str = "Sesión cerrada correctamente."

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "id_usuario": 28,
            "email": "usuario@seedgen.cl",
            "mensaje": "Sesión cerrada correctamente.",
        }
