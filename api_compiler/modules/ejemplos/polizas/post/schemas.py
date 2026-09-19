from datetime import date

from pydantic import BaseModel

from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse


class PolizaSchema(BaseModel):
    id: int
    numero: str
    id_asegurado: int
    nombre_asegurado: str
    fecha_inicio_vigencia: date
    fecha_fin_vigencia: date | None
    monto_asegurado: float
    activo: bool


class CrearPolizaRequest(SeedGenRequest):
    id_asegurado: int
    fecha_inicio_vigencia: date
    fecha_fin_vigencia: date | None = None
    monto_asegurado: float
    activo: bool = True


class CrearPolizaResponse(SeedGenResponse):
    poliza: PolizaSchema

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 201,
            "descrip_http": "HTTP_201_CREATED",
            "poliza": {
                "id": 5002,
                "numero": "POL-2026-00002",
                "id_asegurado": 101,
                "nombre_asegurado": "María González Soto",
                "fecha_inicio_vigencia": "2026-08-01",
                "fecha_fin_vigencia": "2027-07-31",
                "monto_asegurado": 25000000,
                "activo": True,
            },
        }
