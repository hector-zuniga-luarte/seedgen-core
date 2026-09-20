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

api = FastAPI()

compiled_api.mount(api)
