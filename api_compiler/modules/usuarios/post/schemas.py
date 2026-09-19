from datetime import date
from pydantic import EmailStr

from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse
from app.modules.usuarios._resources.schemas import UsuarioSchema


class CrearUsuarioRequest(SeedGenRequest):
    primer_apellido: str
    segundo_apellido: str | None
    nom: str
    nom_preferido: str
    email: EmailStr
    cod_entidad: int
    id_perfil: int
    activo: bool = True
    fecha_fin_vig: date | None = None


class CrearUsuarioResponse(SeedGenResponse):
    usuario: UsuarioSchema

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 201,
            "descrip_http": "HTTP_201_CREATED",
            "usuario": {
                "id_usuario": 30,
                "email": "julian.inostroza.mendez@seedgen.cl",
                "primer_apellido": "Inostroza",
                "segundo_apellido": "Méndez",
                "nom_preferido": "Julián Adolfo",
                "nom": "Julián",
                "cod_entidad": 2,
                "id_perfil": 2,
                "nom_perfil": "Administrador interno",
                "cod_entidad": 3,
                "nom_entidad": "Instituto ABS",
                "activo": True,
                "fecha_fin_vig": None,
            },
        }
