from pydantic import BaseModel
from datetime import datetime


class UsuarioSchema(BaseModel):
    id_usuario: int
    email: str
    primer_apellido: str | None = None
    segundo_apellido: str | None = None
    nom_preferido: str | None = None
    nom: str
    id_perfil: int | None = None
    nom_perfil: str | None = None
    cod_entidad: int | None = None
    nom_entidad: str | None = None
    activo: bool = True
    fecha_fin_vig: datetime | None = None
