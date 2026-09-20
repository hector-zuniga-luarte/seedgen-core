from pydantic import BaseModel
from pydantic import model_validator
from pydantic import EmailStr


class SeedGenRequest(BaseModel):

    @model_validator(mode="before")
    @classmethod
    def normalize(cls, data):

        if not isinstance(data, dict):
            return data

        normalized = {}

        for field_name, value in data.items():

            if isinstance(value, str):
                # Limpiamos espacios en blanco antes y después y normalizamos los espacios de separación a solo uno
                value = value.strip()
                value = " ".join(value.split())

                field_info = cls.model_fields.get(field_name)

                # Los email son siempre en minúsculas
                if field_info and field_info.annotation is EmailStr:
                    value = value.lower()

            normalized[field_name] = value

        return normalized
