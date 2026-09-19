from datetime import date
from pydantic import EmailStr

from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse
from app.modules.usuarios._resources.schemas import UsuarioSchema


class ModificarUsuarioRequest(SeedGenRequest):
    primer_apellido: str
    segundo_apellido: str
    nom: str
    nom_preferido: str
    email: EmailStr
    id_perfil: int
    activo: bool
    fecha_fin_vig: date | None


class ModificarUsuarioResponse(SeedGenResponse):
    usuario: UsuarioSchema

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "usuario": {
                "id": 30,
                "email": "julian.inostroza.mendez@seedgen.cl",
                "primer_apellido": "Inostroza",
                "segundo_apellido": "Méndez",
                "nom_preferido": "Julián Adolfo",
                "nom": "Julián",
                "id_perfil": 2,
                "nom_perfil": "Administrador interno",
                "cod_entidad": 3,
                "nom_entidad": "Instituto ABS",
                "activo": True,
                "fecha_fin_vig": None,
            },
        }
