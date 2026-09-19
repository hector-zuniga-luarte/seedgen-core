from fastapi import APIRouter

from seedgen_core.compiler.catalog.api_catalog import ApiCatalog
from seedgen_core.compiler.catalog.api_catalog import GrammarDiagnostic


class SeedGenCompiledAPI:

    def __init__(
        self,
        routers: list[APIRouter],
        catalog: ApiCatalog,
        diagnostics: list[GrammarDiagnostic],
    ):
        self.routers = routers
        self.catalog = catalog
        self.diagnostics = diagnostics
