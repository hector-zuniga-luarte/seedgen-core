import os
import json
from typing import get_args
from typing import get_type_hints
from typing import get_origin
from dotenv import load_dotenv

load_dotenv()


class Settings:

    # Core settings
    SEEDGEN_TIMEZONE: str
    SEEDGEN_DATE_FORMAT: str
    SEEDGEN_DATETIME_FORMAT: str
    SEEDGEN_DATETIME_SECONDS_FORMAT: str
    SEEDGEN_DATETIME_MICROSECONDS_FORMAT: str

    # Token factory settings
    SEEDGEN_TOKEN_SECRET_KEY: str
    SEEDGEN_TOKEN_ALGORITHM: str

    def __init__(self):
        missings = []

        type_hints = get_type_hints(self.__class__)

        for attr, type in type_hints.items():
            str_value = os.environ.get(attr)
            if str_value is None:
                missings.append(attr)
                continue

            if get_origin(type) is list:
                subtype = get_args(type)[0]

                valores = [v.strip() for v in str_value.split(",") if v.strip()]

                if subtype is int:
                    valor = [int(v) for v in valores]

                elif subtype is str:
                    valor = valores

                else:
                    valor = valores
            elif type == int:
                valor = int(str_value)
            elif type == bool:
                valor = str_value.lower() == "true"
            elif type == dict:
                try:
                    valor = json.loads(str_value)
                    if not isinstance(valor, dict):
                        raise ValueError()
                except Exception:
                    raise ValueError(f"Environment variable {attr} is not a valid dict")
            else:
                valor = str_value

            setattr(self, attr, valor)

        if missings:
            raise RuntimeError(f"Environment variables missing: {', '.join(missings)}")


# Instancia global
settings = Settings()
