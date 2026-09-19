from datetime import date

from pydantic import BaseModel

from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse


class SiniestroSchema(BaseModel):
    id: int
    numero: str
    id_poliza: int
    numero_poliza: str
    id_asegurado: int
    nombre_asegurado: str
    estado: str
    fecha_registro: date
    observacion: str | None


class CrearSiniestroRequest(SeedGenRequest):
    id_poliza: int
    fecha_registro: date
    observacion: str | None = None


class CrearSiniestroResponse(SeedGenResponse):
    siniestro: SiniestroSchema

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 201,
            "descrip_http": "HTTP_201_CREATED",
            "siniestro": {
                "id": 9002,
                "numero": "SIN-2026-00002",
                "id_poliza": 5001,
                "numero_poliza": "POL-2026-00001",
                "id_asegurado": 101,
                "nombre_asegurado": "María González Soto",
                "estado": "REGISTRADO",
                "fecha_registro": "2026-07-26",
                "observacion": "Daño informado por el asegurado.",
            },
        }
