from datetime import date

from pydantic import BaseModel

from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse


class SiniestroSchema(BaseModel):
    id: int
    numero: str
    id_poliza: int
    estado: str
    fecha_aprobacion: date | None
    observacion: str | None


class AprobarSiniestroRequest(SeedGenRequest):
    observacion: str | None = None


class AprobarSiniestroResponse(SeedGenResponse):
    siniestro: SiniestroSchema

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "siniestro": {
                "id": 9001,
                "numero": "SIN-2026-00001",
                "id_poliza": 5001,
                "estado": "APROBADO",
                "fecha_aprobacion": "2026-07-26",
                "observacion": "Siniestro aprobado según antecedentes revisados.",
            },
        }
