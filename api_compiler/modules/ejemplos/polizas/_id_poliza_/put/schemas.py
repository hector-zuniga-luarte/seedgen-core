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


class ModificarPolizaRequest(SeedGenRequest):
    fecha_inicio_vigencia: date
    fecha_fin_vigencia: date | None = None
    monto_asegurado: float
    activo: bool = True


class ModificarPolizaResponse(SeedGenResponse):
    poliza: PolizaSchema

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "poliza": {
                "id": 5001,
                "numero": "POL-2026-00001",
                "id_asegurado": 101,
                "nombre_asegurado": "María González Soto",
                "fecha_inicio_vigencia": "2026-01-01",
                "fecha_fin_vigencia": "2026-12-31",
                "monto_asegurado": 15000000,
                "activo": True,
            },
        }
