from pydantic import BaseModel

from datetime import date

from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse


class ObtenerPolizasRequest(SeedGenRequest):
    pass


class PolizaSchema(BaseModel):
    id: int
    numero_poliza: str
    nombre_asegurado: str
    tipo_seguro: str
    fecha_inicio: date
    fecha_fin: date
    vigente: bool


class ObtenerPolizasResponse(SeedGenResponse):
    polizas: list[PolizaSchema]

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "polizas": [
                {
                    "id": 1,
                    "numero_poliza": "POL-000001",
                    "nombre_asegurado": "Juan Pérez González",
                    "tipo_seguro": "Seguro automotriz",
                    "fecha_inicio": "2026-01-01",
                    "fecha_fin": "2026-12-31",
                    "vigente": True,
                },
                {
                    "id": 2,
                    "numero_poliza": "POL-000002",
                    "nombre_asegurado": "María González Soto",
                    "tipo_seguro": "Seguro hogar",
                    "fecha_inicio": "2026-03-01",
                    "fecha_fin": "2027-02-28",
                    "vigente": True,
                },
            ],
        }
