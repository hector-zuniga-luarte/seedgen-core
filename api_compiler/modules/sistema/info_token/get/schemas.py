from app.core.transport.responses.seedgen_response import SeedGenResponse


class SistemaInfoTokenResponse(SeedGenResponse):
    id: int = None
    email: str = None
    nom_completo: str = None
    id_perfil: int = None
    tiempo_restante: str = None
    tiempo_restante_segundos: float = None

    @classmethod
    def example(cls):
        return {
            "id": 28,
            "email": "usuario@seedgen.cl",
            "nom_completo": "Eduardo Vildósola Palma",
            "id_perfil": 2,
            "tiempo_restante": "29 minutos 32 segundos",
            "tiempo_restante_segundos": 1772.76,
        }
