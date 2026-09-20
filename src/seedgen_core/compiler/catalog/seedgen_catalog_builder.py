from pathlib import Path

from seedgen_core.compiler.catalog.api_catalog import (
    ApiCatalog,
    ApiEndpoint,
)
from seedgen_core.compiler.routers.endpoint_route import EndpointRoute
from seedgen_core.compiler.catalog.seedgen_module_loader import (
    SeedGenModuleLoader,
)


class SeedGenCatalogBuilder:

    @staticmethod
    def build(
        application_root: Path,
    ) -> ApiCatalog:

        # Discover endpoint definitions from the filesystem.
        # The directory structure is the seedGen API grammar, so the
        # catalog is built without importing endpoint Python modules.
        endpoints: list[ApiEndpoint] = []
        module_names: list[str] = []

        endpoint_files = sorted(
            application_root.rglob("endpoint.py"),
        )

        for endpoint_file in endpoint_files:

            endpoint = SeedGenCatalogBuilder._build_endpoint(
                endpoint_file=endpoint_file,
                application_root=application_root,
            )

            endpoints.append(endpoint)

            if endpoint.module not in module_names:
                module_names.append(endpoint.module)

        # Module metadata is loaded after endpoint discovery so the
        # catalog can associate each endpoint with its module without
        # coupling filesystem discovery to Python module loading.
        modules = SeedGenModuleLoader.load(
            application_root,
            module_names,
        )

        return ApiCatalog(
            endpoints=endpoints,
            modules=modules,
        )

    @staticmethod
    def _build_endpoint(
        endpoint_file: Path,
        application_root: Path,
    ) -> ApiEndpoint:

        # Interpret the endpoint relative to the compilation root.
        # The compilation scope is the boundary between filesystem
        # structure and API structure; absolute filesystem paths must
        # never become part of an API route.
        relative = endpoint_file.relative_to(
            application_root,
        )

        # The directory immediately above endpoint.py defines the
        # HTTP method according to the seedGen endpoint grammar.
        method = relative.parent.name.upper()

        # The first directory below the compilation root defines the
        # API module.
        module = relative.parts[0]

        # Convert the filesystem location into the Python import path
        # that will later be used by the router loader.
        python_module = ".".join(
            relative.with_suffix("").parts,
        )

        # EndpointRoute interprets the remaining directory structure
        # according to the seedGen routing grammar and provides both
        # the endpoint-relative route and its module prefix.
        route_info = EndpointRoute.from_file(
            endpoint_file,
        )

        return ApiEndpoint(
            filesystem_path=endpoint_file,
            python_module=python_module,
            method=method,
            route=route_info.route,
            module=module,
            module_route=route_info.prefix_route,
            resource_parts=route_info.resource_parts,
            path_parameters=route_info.path_parameters,
        )
