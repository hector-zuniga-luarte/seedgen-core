from pathlib import Path

from seedgen_core.compiler.catalog.seedgen_catalog_builder import (
    SeedGenCatalogBuilder,
)
from seedgen_core.compiler.context.seedgen_compilation_context import (
    SeedGenCompilationContext,
)
from seedgen_core.compiler.seedgen_api_compiler import SeedGenCatalogValidator
from seedgen_core.compiler.catalog.api_catalog import ApiCatalogBuildResult


class SeedGenBootstrap:

    @staticmethod
    def discover(application_root: Path) -> ApiCatalogBuildResult:

        token = SeedGenCompilationContext.set_application_root(
            application_root,
        )

        try:
            catalog = SeedGenCatalogBuilder.build(
                application_root,
            )

            diagnostics = SeedGenCatalogValidator.validate(
                catalog,
            )

            return ApiCatalogBuildResult(
                catalog=catalog,
                diagnostics=diagnostics,
            )

        finally:
            SeedGenCompilationContext.reset(token)
