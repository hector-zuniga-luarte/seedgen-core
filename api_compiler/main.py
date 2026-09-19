from pathlib import Path

from fastapi import FastAPI

from seedgen_core.compiler.seedgen_api_compiler import (
    SeedGenAPICompiler,
)
from seedgen_core.compiler.catalog.api_catalog_json_renderer import (
    ApiCatalogJsonRenderer,
)

compiled_api = SeedGenAPICompiler.compile(
    application_root=Path("modules"),
)

print(
    ApiCatalogJsonRenderer.render(
        compiled_api,
    )
)

api = FastAPI()

for router in compiled_api.routers:
    api.include_router(router)
