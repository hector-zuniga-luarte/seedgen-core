import json
import uuid

from fastapi import status
from seedgen_core.endpoint.errors.raise_seedgen_error import raise_seedgen_error
from seedgen_core.endpoint.errors.seedgen_error import SeedGenError
from seedgen_core.endpoint.errors.error_public_information import (
    ErrorPublicInformation,
)
from seedgen_core.endpoint.errors.error_debug_information import (
    ErrorDebugInformation,
)


def seedgen_logical_error():
    raise_seedgen_error(
        http_status_code=status.HTTP_400_BAD_REQUEST,
        message="Debe ingresar una contraseña.",
        debug_message="La contraseña nueva no puede ser vacía.",
    )


try:
    seedgen_logical_error()
except SeedGenError as error:
    print(
        json.dumps(
            error.to_dict(),
            indent=4,
            ensure_ascii=False,
        )
    )
