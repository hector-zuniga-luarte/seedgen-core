from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse

from app.modules.ejemplos._resources.schemas import PolizaSchema


class ObtenerPolizasVigentesRequest(SeedGenRequest):
    rut: int


class ObtenerPolizasVigentesResponse(SeedGenResponse):
    codigo_cliente: str
    polizas: list[PolizaSchema]

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "codigo_cliente": "1002458",
            "polizas": [
                {
                    "numero_poliza": "POL-00014587",
                    "ramo": "Automóvil",
                    "producto": "Cobertura Full",
                    "fecha_inicio": "2026-01-01",
                    "fecha_termino": "2027-01-01",
                },
                {
                    "numero_poliza": "POL-00017854",
                    "ramo": "Hogar",
                    "producto": "Protección Integral",
                    "fecha_inicio": "2025-10-15",
                    "fecha_termino": "2026-10-15",
                },
            ],
        }
