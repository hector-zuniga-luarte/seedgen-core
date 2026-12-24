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

        load_errors = {error.endpoint_file: error for error in compiled_api.load_errors}

        diagnostics = {
            diagnostic.endpoint_file: diagnostic
            for diagnostic in compiled_api.diagnostics
        }

        module_endpoints: dict[str, list] = {}

        for endpoint in compiled_api.catalog.endpoints:
            module_endpoints.setdefault(
                endpoint.module,
                [],
            ).append(endpoint)

        module_counts: dict[str, dict[str, int]] = {}

        for module in compiled_api.catalog.modules:

            endpoints = module_endpoints.get(module.name, [])

            module_counts[module.name] = {
                "loaded": 0,
                "rejected": 0,
                "errors": 0,
            }

            for endpoint in endpoints:

                if endpoint.filesystem_path in diagnostics:
                    module_counts[module.name]["rejected"] += 1

                elif endpoint.filesystem_path in load_errors:
                    module_counts[module.name]["errors"] += 1

                else:
                    module_counts[module.name]["loaded"] += 1

        print()
        print("=" * 60)
        print(" seedGen API Compiler")
        print("=" * 60)

        print()
        print(" Application")
        print(f" └─ {compiled_api.application_root}")

        print()
        print(" Catalog")
        print(f" ├─ Modules found   : " f"{len(compiled_api.catalog.modules)}")
        print(f" └─ Endpoints found : " f"{len(compiled_api.catalog.endpoints)}")

        print()
        print(" Modules")

        for module_index, module in enumerate(compiled_api.catalog.modules):
            is_last_module = module_index == len(compiled_api.catalog.modules) - 1

            module_branch = "└─" if is_last_module else "├─"

            print(f" {module_branch} {module.name}")

            endpoints = module_endpoints.get(
                module.name,
                [],
            )

            for endpoint_index, endpoint in enumerate(endpoints):
                is_last_endpoint = endpoint_index == len(endpoints) - 1

                endpoint_branch = "   └─" if is_last_endpoint else "   ├─"

                if endpoint.filesystem_path in diagnostics:
                    status = "[REJECT]"

                elif endpoint.filesystem_path in load_errors:
                    status = "[ERROR]"

                else:
                    status = "[LOAD]"

                print(
                    f" {endpoint_branch} "
                    f"{status} "
                    f"{endpoint.method} "
                    f"{endpoint.public_route}"
                )

                error = load_errors.get(
                    endpoint.filesystem_path,
                )

                if error:
                    print(
                        f"       └─ " f"{type(error.error).__name__}: " f"{error.error}"
                    )

            if not is_last_module:
                print()

        print()
        print("=" * 60)
        print(" Compilation completed")
        print("=" * 60)

        print()
        print(f" Endpoints   : {len(compiled_api.catalog.endpoints)}")

        print(f" Loaded      : {len(compiled_api.routers)}")

        for module, counts in module_counts.items():
            if counts["loaded"]:
                print(f"   {module:<20}: {counts['loaded']}")

        print()
        print(f" Rejected    : {len(compiled_api.diagnostics)}")

        for module, counts in module_counts.items():
            if counts["rejected"]:
                print(f"   {module:<20}: {counts['rejected']}")

        print(f" Errors      : {len(compiled_api.load_errors)}")

        for module, counts in module_counts.items():
            if counts["errors"]:
                print(f"   {module:<20}: {counts['errors']}")

        print(f" Routers     : {len(compiled_api.routers)}")

        print()
        print("=" * 60)
