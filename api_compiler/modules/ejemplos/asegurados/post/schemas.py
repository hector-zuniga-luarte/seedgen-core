from datetime import date

from pydantic import BaseModel
from pydantic import EmailStr

from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse


class AseguradoSchema(BaseModel):
    id: int
    rut: str
    nombre: str
    primer_apellido: str
    segundo_apellido: str | None
    email: EmailStr
    fecha_nacimiento: date | None
    activo: bool


class CrearAseguradoRequest(SeedGenRequest):
    rut: str
    nombre: str
    primer_apellido: str
    segundo_apellido: str | None = None
    email: EmailStr
    fecha_nacimiento: date | None = None
    activo: bool = True


class CrearAseguradoResponse(SeedGenResponse):
    asegurado: AseguradoSchema

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 201,
            "descrip_http": "HTTP_201_CREATED",
            "asegurado": {
                "id": 101,
                "rut": "98765432-1",
                "nombre": "María",
                "primer_apellido": "González",
                "segundo_apellido": "Soto",
                "email": "maria.gonzalez@correo.cl",
                "fecha_nacimiento": "1990-04-20",
                "activo": True,
            },
        }
