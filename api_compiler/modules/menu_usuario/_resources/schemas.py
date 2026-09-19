from typing import Literal
from pydantic import BaseModel
from pydantic import model_validator


class MenuItemSchema(BaseModel):
    tipo: Literal["router", "separador"]
    nom: str | None = None
    url: str | None = None

    @model_validator(mode="after")
    def validar_router(self):
        if self.tipo == "router":
            if not self.nom or not self.url:
                raise ValueError("router requiere nom y url")
        return self


class MenuGrupoSchema(BaseModel):
    nom: str
    items: list[MenuItemSchema]
