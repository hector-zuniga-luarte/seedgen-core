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
                "routers": len(compiled_api.routers),
                "diagnostics": len(compiled_api.diagnostics),
            },
            "application_root": (compiled_api.application_root.as_posix()),
            "endpoints": [
                {
                    "module": endpoint.module,
                    "method": endpoint.method,
                    "route": endpoint.route,
                    "python_module": endpoint.python_module,
                    "parameters": endpoint.path_parameters,
                    "filesystem_path": (endpoint.filesystem_path.as_posix()),
                }
                for endpoint in compiled_api.catalog.endpoints
            ],
            "routers": [
                {
                    "prefix": compiled_router.prefix,
                    "routes": [
                        {
                            "path": route.path,
                            "effective_path": (
                                compiled_router.prefix
                                if route.path in ("", "/")
                                else (
                                    compiled_router.prefix.rstrip("/")
                                    + "/"
                                    + route.path.lstrip("/")
                                )
                            ),
                            "methods": sorted(route.methods),
                            "name": route.name,
                            "summary": route.summary,
                            "description": route.description,
                            "tags": route.tags,
                        }
                        for route in compiled_router.router.routes
                    ],
                }
                for compiled_router in compiled_api.routers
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
