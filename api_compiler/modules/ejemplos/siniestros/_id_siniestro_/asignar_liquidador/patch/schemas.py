from pydantic import BaseModel

from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse


class SiniestroSchema(BaseModel):
    id: int
    numero: str
    id_poliza: int
    estado: str
    id_liquidador: int | None
    nombre_liquidador: str | None


class AsignarLiquidadorRequest(SeedGenRequest):
    id_liquidador: int


class AsignarLiquidadorResponse(SeedGenResponse):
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
                "estado": "EN_LIQUIDACION",
                "id_liquidador": 45,
                "nombre_liquidador": "Juan Pérez Contreras",
            },
        }
