from pydantic import EmailStr

from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse


class LoginRequest(SeedGenRequest):
    email: EmailStr
    clave: str


class LoginResponse(SeedGenResponse):
    autenticado: bool = False

    access_token: str | None = None
    refresh_token: str | None = None
    token_type: str = "bearer"

    nom_sistema: str = None

    cod_entidad: int = None
    nom_entidad: str = None

    color_primary: str = None
    color_primary_foreground: str = None

    tema_visual_dual: bool = False
    modo_tema_visual: str = None

    logo: str = None
    logo_dark: str = None
    logo_icono: str = None

    placeholder_usuario: str = None

    id_usuario: int = None
    email: str = None

    nom_preferido: str | None = None
    primer_apellido: str = None
    segundo_apellido: str | None = None
    nom: str = None
    nom_completo: str = None

    id_perfil: int = None
    nom_perfil: str = None

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "autenticado": True,
            "access_token": "wiZW1haWwiOieyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....",
            "refresh_token": "wiZW1haWwiOieyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
            "token_type": "bearer",
            "nom_sistema": "seedGen app",
            "cod_entidad": 1,
            "nom_entidad": "Administración informática del sistema",
            "color_primary": "#6366f1",
            "color_primary_foreground": "#f0f0e6",
            "tema_visual_dual": True,
            "modo_tema_visual": "dark",
            "logo": "seedgen.svg",
            "logo_dark": "seedgen-dark.svg",
            "logo_icono": "seedgen-icon.svg",
            "placeholder_usuario": "usuario@seedgen.cl",
            "id_usuario": 28,
            "email": "usuario@seedgen.cl",
            "nom_preferido": "Eduardo",
            "primer_apellido": "Vildósola",
            "segundo_apellido": "Palma",
            "nom": "Luis Eduardo",
            "nom_completo": "Eduardo Vildósola Palma",
            "id_perfil": 3,
            "nom_perfil": "Administrador de carrera",
        }
