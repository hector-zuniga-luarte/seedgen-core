from pathlib import Path
from fastapi import APIRouter, FastAPI

from seedgen_core.compiler.catalog.api_catalog import ApiCatalog
from seedgen_core.compiler.catalog.api_catalog import GrammarDiagnostic
from seedgen_core.compiler.routers.seedgen_compiled_router import SeedGenCompiledRouter
from seedgen_core.compiler.routers.seedgen_load_error import SeedGenLoadError


class SeedGenCompiledAPI:

    def __init__(
        self,
        application_root: Path,
        routers: list[SeedGenCompiledRouter],
        catalog: ApiCatalog,
        diagnostics: list[GrammarDiagnostic],
        load_errors: list[SeedGenLoadError],
    ):
        self.application_root = application_root
        self.routers = routers
        self.catalog = catalog
        self.diagnostics = diagnostics
        self.load_errors = load_errors

    def mount(
        self,
        api: FastAPI,
    ) -> None:

        for compiled_router in self.routers:

            api.include_router(
                compiled_router.router,
                prefix=compiled_router.prefix,
            )
