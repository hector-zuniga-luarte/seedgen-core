from dataclasses import dataclass
from pathlib import Path

from seedgen_core.compiler.catalog.catalog_module import CatalogModule


@dataclass(slots=True)
class ApiEndpoint:

    # Información física
    filesystem_path: Path
    python_module: str

    # Información REST
    method: str
    route: str

    # Información estructural
    module: str
    module_route: str
    resource_parts: list[str]
    path_parameters: list[str]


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
