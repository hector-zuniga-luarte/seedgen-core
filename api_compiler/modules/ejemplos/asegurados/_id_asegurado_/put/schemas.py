from datetime import date

from pydantic import BaseModel

from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse


class AseguradoSchema(BaseModel):
    id: int
    rut: str
    nombre: str
    primer_apellido: str
    segundo_apellido: str | None
    email: str
    fecha_nacimiento: date | None
    activo: bool


class ModificarAseguradoRequest(SeedGenRequest):
    nombre: str
    primer_apellido: str
    segundo_apellido: str | None = None
    email: str
    fecha_nacimiento: date | None = None
    activo: bool = True


class ModificarAseguradoResponse(SeedGenResponse):
    asegurado: AseguradoSchema

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "asegurado": {
                "id": 100,
                "rut": "12345678-9",
                "nombre": "Carlos",
                "primer_apellido": "Pérez",
                "segundo_apellido": "González",
                "email": "carlos.perez@correo.cl",
                "fecha_nacimiento": "1985-06-15",
                "activo": True,
            },
        }
