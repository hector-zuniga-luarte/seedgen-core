from pathlib import Path

from seedgen_core.compiler.catalog.seedgen_catalog_builder import (
    SeedGenCatalogBuilder,
)
from seedgen_core.compiler.seedgen_compiled_api import (
    SeedGenCompiledAPI,
)


class SeedGenAPICompiler:

    @staticmethod
    def compile(
        application_root: Path,
    ) -> SeedGenCompiledAPI:

        catalog = SeedGenCatalogBuilder.build(
            application_root=application_root,
        )

        return SeedGenCompiledAPI(
            routers=[],
            catalog=catalog,
            diagnostics=[],
        )
