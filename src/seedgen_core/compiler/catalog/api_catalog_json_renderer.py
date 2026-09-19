import json

from seedgen_core.compiler.seedgen_compiled_api import (
    SeedGenCompiledAPI,
)


class ApiCatalogJsonRenderer:

    @staticmethod
    def render(
        compiled_api: SeedGenCompiledAPI,
    ) -> str:

        data = {
            "summary": {
                "endpoints": len(compiled_api.catalog.endpoints),
                "diagnostics": len(compiled_api.diagnostics),
            },
            "endpoints": [
                {
                    "module": endpoint.module,
                    "method": endpoint.method,
                    "route": endpoint.route,
                    "python_module": endpoint.python_module,
                    "parameters": endpoint.path_parameters,
                    "filesystem_path": endpoint.filesystem_path.as_posix(),
                }
                for endpoint in compiled_api.catalog.endpoints
            ],
            "diagnostics": [
                {
                    "file": diagnostic.endpoint_file.as_posix(),
                    "message": diagnostic.message,
                }
                for diagnostic in compiled_api.diagnostics
            ],
        }

        return json.dumps(
            data,
            indent=4,
            ensure_ascii=False,
        )
