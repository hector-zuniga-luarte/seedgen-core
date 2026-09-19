from datetime import date

from pydantic import BaseModel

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
    id_liquidador: int | None
    nombre_liquidador: str | None
    observacion: str | None


class ObtenerSiniestroResponse(SeedGenResponse):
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
                "numero_poliza": "POL-2026-00001",
                "id_asegurado": 101,
                "nombre_asegurado": "María González Soto",
                "estado": "EN_LIQUIDACION",
                "fecha_registro": "2026-07-20",
                "id_liquidador": 45,
                "nombre_liquidador": "Juan Pérez Contreras",
                "observacion": "Pendiente revisión de antecedentes.",
            },
        }
