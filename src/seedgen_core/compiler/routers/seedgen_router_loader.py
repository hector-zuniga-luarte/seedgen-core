import importlib.util
import sys
import traceback

from seedgen_core.compiler.catalog.api_catalog import ApiCatalog
from seedgen_core.compiler.catalog.api_catalog import GrammarDiagnostic
from seedgen_core.compiler.context.seedgen_compilation_context import (
    SeedGenCompilationContext,
)
from seedgen_core.compiler.routers.endpoint_route import EndpointRoute
from seedgen_core.compiler.routers.seedgen_compiled_router import (
    SeedGenCompiledRouter,
)
from seedgen_core.compiler.routers.seedgen_load_error import SeedGenLoadError
from seedgen_core.compiler.diagnostics.seedgen_endpoint_contract_validator import (
    SeedGenEndpointContractValidator,
)


class SeedGenRouterLoader:

    @staticmethod
    def load(
        catalog: ApiCatalog,
        diagnostics: list[GrammarDiagnostic],
    ) -> tuple[
        list[SeedGenCompiledRouter],
        list[SeedGenLoadError],
    ]:

        routers = []
        load_errors = []

        # Module metadata is indexed by module name so that endpoint
        # routers can inherit their catalog-defined metadata when loaded.
        module_metadata = {module.name: module for module in catalog.modules}

        # An endpoint with one or more grammar diagnostics must not be
        # loaded. Keep this decision here so the loader only processes
        # endpoints that have already passed structural validation.
        invalid_files = {diagnostic.endpoint_file for diagnostic in diagnostics}

        for endpoint in catalog.endpoints:

            if endpoint.filesystem_path in invalid_files:
                continue

            try:

                application_root = SeedGenCompilationContext.application_root()

                if str(application_root) not in sys.path:
                    sys.path.insert(
                        0,
                        str(application_root),
                    )

                # Load the endpoint module from the filesystem path discovered
                # by the catalog. The compilation context provides the
                # application root required while the endpoint is imported.
                spec = importlib.util.spec_from_file_location(
                    endpoint.python_module,
                    endpoint.filesystem_path,
                )

                endpoint_module = importlib.util.module_from_spec(
                    spec,
                )

                # The module prefix is derived from the seedGen filesystem
                # structure, independently from the endpoint route itself.
                module_route = EndpointRoute.module_route(
                    endpoint.module,
                )

                sys.modules[endpoint.python_module] = endpoint_module

                spec.loader.exec_module(
                    endpoint_module,
                )

                # Validate that every endpoint function complies with the seedGen execution contract.
                for route in endpoint_module.router.routes:

                    if hasattr(route, "endpoint"):
                        SeedGenEndpointContractValidator.validate(
                            route.endpoint,
                        )

                # Apply catalog metadata to routes that do not define their
                # own tags. Endpoint-specific metadata always takes precedence.
                metadata = module_metadata.get(
                    endpoint.module,
                )

                if metadata:

                    for route in endpoint_module.router.routes:

                        if not route.tags:
                            route.tags = [metadata.title]

                # FastAPI normalizes a root route to an empty path when routers
                # are composed. Preserve that representation because the
                # compiled router will be mounted using its module prefix.
                for route in endpoint_module.router.routes:

                    if route.path == "/":
                        route.path = ""

                # Keep the original FastAPI router together with the prefix
                # required to mount it. The compiler must not reconstruct or
                # modify FastAPI route definitions.
                routers.append(
                    SeedGenCompiledRouter(
                        router=endpoint_module.router,
                        prefix=module_route,
                    )
                )

            except Exception as error:
                # Debugging an endpoint load failure is difficult without the traceback. The traceback is printed to the console so developers can see what went wrong while the compiler continues to process other endpoints.
                # traceback.print_exc()

                load_errors.append(
                    SeedGenLoadError(
                        endpoint_file=endpoint.filesystem_path,
                        method=endpoint.method,
                        route=endpoint.route,
                        error=error,
                    )
                )

                continue

        return routers, load_errors
