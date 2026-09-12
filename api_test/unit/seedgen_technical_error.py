from pathlib import Path
import json

from seedgen_core.endpoint.errors.exception_stack import build_exception_stack
from seedgen_core.endpoint.errors.raise_technical_seedgen_error import (
    raise_technical_seedgen_error,
)


def prueba_error_tecnico():

    try:
        resultado = 10 / 0

    except Exception as ex:

        try:
            raise_technical_seedgen_error(
                ex,
                application_root=Path("api_test"),
            )

        except Exception as error:

            print(
                json.dumps(
                    error.to_dict(),
                    indent=4,
                    ensure_ascii=False,
                )
            )


prueba_error_tecnico()
