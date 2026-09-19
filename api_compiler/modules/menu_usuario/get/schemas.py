from app.core.transport.responses.seedgen_response import SeedGenResponse

from app.modules.menu_usuario._resources.schemas import MenuGrupoSchema


class MenuUsuarioResponse(SeedGenResponse):
    menu: list[MenuGrupoSchema]

    @classmethod
    def example(cls):
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "menu": [
                {
                    "nom": "Administración",
                    "items": [
                        {
                            "tipo": "router",
                            "nom": "Parámetros",
                            "url": "/app/admin/parametros",
                        },
                        {
                            "tipo": "router",
                            "nom": "Usuarios",
                            "url": "/app/admin/usuarios",
                        },
                        {
                            "tipo": "router",
                            "nom": "Perfiles",
                            "url": "/app/admin/perfiles",
                        },
                        {"tipo": "separador"},
                        {
                            "tipo": "router",
                            "nom": "Asignaturas",
                            "url": "/app/admin/asignaturas",
                        },
                        {
                            "tipo": "router",
                            "nom": "Talleres",
                            "url": "/app/admin/talleres",
                        },
                        {"tipo": "separador"},
                        {
                            "tipo": "router",
                            "nom": "Programación",
                            "url": "/app/admin/programacion",
                        },
                    ],
                }
            ],
        }
