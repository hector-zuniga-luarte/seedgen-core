from pydantic import Field

from app.core.transport.responses.seedgen_response import SeedGenResponse
from app.modules.usuarios._resources.schemas import UsuarioSchema


class ListaUsuariosResponse(SeedGenResponse):
    usuarios: list[UsuarioSchema] = Field(default_factory=list)

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "usuarios": [
                {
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
                {
                    "id": 29,
                    "email": "maria.schuster.espindola@seedgen.cl",
                    "primer_apellido": "Schuster",
                    "segundo_apellido": "Espíndola",
                    "nom_preferido": "Eugenia",
                    "nom": "María Eugenia",
                    "id_perfil": 4,
                    "nom_perfil": "Docente",
                    "cod_entidad": 3,
                    "nom_entidad": "Instituto ABS",
                    "activo": True,
                    "fecha_fin_vig": None,
                },
            ],
        }
