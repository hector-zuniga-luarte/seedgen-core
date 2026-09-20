from pathlib import Path

from seedgen_core.compiler.context.seedgen_compilation_context import (
    SeedGenCompilationContext,
)
from seedgen_core.compiler.catalog.seedgen_catalog_builder import (
    SeedGenCatalogBuilder,
)
from seedgen_core.compiler.diagnostics.seedgen_catalog_validator import (
    SeedGenCatalogValidator,
)
from seedgen_core.compiler.routers.seedgen_router_loader import (
    SeedGenRouterLoader,
)
from seedgen_core.compiler.seedgen_compiled_api import (
    SeedGenCompiledAPI,
)


class SeedGenAPICompiler:

    @staticmethod
    def compile(
        application_root: Path,
    ) -> SeedGenCompiledAPI:

        # Normalize the compilation scope before it is used by any
        # component. The compilation context and catalog discovery
        # must operate on the same absolute filesystem boundary.
        application_root = application_root.resolve()

        # The compilation root is temporarily exposed through the
        # compilation context because endpoint modules may need it
        # while they are being imported.
        token = SeedGenCompilationContext.set_application_root(
            application_root,
        )

        try:

            # Build the semantic catalog from the filesystem structure.
            # The catalog describes what seedGen discovered, but does
            # not load the endpoint Python modules yet.
            catalog = SeedGenCatalogBuilder.build(
                application_root=application_root,
            )

            # Validate the catalog against the seedGen endpoint grammar.
            # Diagnostics are collected so the compiler can report all
            # structural problems together instead of stopping at the
            # first invalid endpoint.
            diagnostics = SeedGenCatalogValidator.validate(
                catalog,
            )

            # Load only the endpoints that passed structural validation.
            # The loader returns semantic compiled-router objects rather
            # than exposing the FastAPI mounting details to the compiler.
            routers, load_errors = SeedGenRouterLoader.load(
                catalog=catalog,
                diagnostics=diagnostics,
            )

            compiled_api = SeedGenCompiledAPI(
                application_root=application_root,
                routers=routers,
                catalog=catalog,
                diagnostics=diagnostics,
                load_errors=load_errors,
            )

            # The compiler is the public boundary of the compilation
            # process, so it is responsible for presenting the final
            # compilation result. Internal compiler components remain
            # silent and focused exclusively on their own responsibilities.
            SeedGenAPICompiler._print_summary(
                compiled_api,
            )

            return compiled_api

        finally:

            # Restore the previous compilation context even when a
            # compilation stage raises an exception.
            SeedGenCompilationContext.reset(token)

    @staticmethod
    def _print_summary(
        compiled_api: SeedGenCompiledAPI,
    ) -> None:

        catalog = compiled_api.catalog
        diagnostics = compiled_api.diagnostics
        routers = compiled_api.routers
        load_errors = compiled_api.load_errors

        diagnostics_by_file = {}

        for diagnostic in diagnostics:

            diagnostics_by_file.setdefault(
                diagnostic.endpoint_file,
                [],
            ).append(
                diagnostic,
            )

        load_errors_by_file = {}

        for load_error in load_errors:

            load_errors_by_file.setdefault(
                load_error.endpoint_file,
                [],
            ).append(
                load_error,
            )

        rejected = sum(
            1
            for endpoint in catalog.endpoints
            if endpoint.filesystem_path in diagnostics_by_file
        )

        errors = sum(
            1
            for endpoint in catalog.endpoints
            if endpoint.filesystem_path in load_errors_by_file
        )

        print()
        print("=" * 60)
        print(" seedGen API Compiler")
        print("=" * 60)
        print()

        print(" Application")
        print(f" └─ {compiled_api.application_root}")
        print()

        print(" Catalog")
        print(f" ├─ Endpoints found : " f"{len(catalog.endpoints)}")
        print(f" └─ Modules found   : " f"{len(catalog.modules)}")
        print()

        print(" Endpoints")

        for endpoint in catalog.endpoints:

            endpoint_diagnostics = diagnostics_by_file.get(
                endpoint.filesystem_path,
                [],
            )

            endpoint_load_errors = load_errors_by_file.get(
                endpoint.filesystem_path,
                [],
            )

            if endpoint_diagnostics:

                print(f" ├─ [REJECT] " f"{endpoint.method} {endpoint.route}")

                for diagnostic in endpoint_diagnostics:

                    print(f" │  └─ " f"{diagnostic.message}")

            elif endpoint_load_errors:

                print(f" ├─ [ERROR]  " f"{endpoint.method} {endpoint.route}")

                for load_error in endpoint_load_errors:

                    print(
                        f" │  └─ "
                        f"{type(load_error.error).__name__}: "
                        f"{load_error.error}"
                    )

            else:

                print(f" ├─ [LOAD]   " f"{endpoint.method} {endpoint.route}")

        print()

        print("=" * 60)

        if diagnostics or load_errors:

            print(" Compilation completed with errors")

        else:

            print(" Compilation completed successfully")

        print("=" * 60)
        print()

        print(f" Endpoints   : " f"{len(catalog.endpoints)}")
        print(f" Loaded      : " f"{len(routers)}")
        print(f" Rejected    : " f"{rejected}")
        print(f" Errors      : " f"{errors}")
        print(f" Routers     : " f"{len(routers)}")
        print(f" Diagnostics : " f"{len(diagnostics)}")

        print()
        print("=" * 60)
        print()
