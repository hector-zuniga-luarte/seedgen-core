from dataclasses import dataclass
from pathlib import Path

from seedgen_core.compiler.catalog.catalog_module import CatalogModule


@dataclass(slots=True)
class ApiEndpoint:

    # Physical information
    filesystem_path: Path
    python_module: str

    # REST information
    method: str
    route: str

    # Structural information
    module: str
    module_route: str
    resource_parts: list[str]
    path_parameters: list[str]

    @property
    def public_route(self) -> str:
        route = self.module_route.rstrip("/") + "/" + self.route.lstrip("/")

        return route.rstrip("/")


@dataclass(slots=True)
class ApiCatalog:

    endpoints: list[ApiEndpoint]
    modules: list[CatalogModule]


@dataclass(slots=True)
class GrammarDiagnostic:

    endpoint_file: Path
    message: str


@dataclass(slots=True)
class ApiCatalogBuildResult:

    catalog: ApiCatalog
    diagnostics: list[GrammarDiagnostic]
