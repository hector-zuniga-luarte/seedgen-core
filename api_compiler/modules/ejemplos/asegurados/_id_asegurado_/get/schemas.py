from datetime import date

from pydantic import BaseModel

from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse


class AseguradoSchema(BaseModel):
    id: int
    rut: str
    primer_apellido: str
    segundo_apellido: str | None
    nom: str
    email: str
    activo: bool
    fecha_nacimiento: date | None


class ObtenerAseguradoResponse(SeedGenResponse):
    asegurado: AseguradoSchema

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "asegurado": {
                "id": 100,
                "rut": "12345678-9",
                "primer_apellido": "Pérez",
                "segundo_apellido": "González",
                "nom": "Juan",
                "email": "juan.perez@example.cl",
                "activo": True,
                "fecha_nacimiento": "1985-05-10",
            },
        }
