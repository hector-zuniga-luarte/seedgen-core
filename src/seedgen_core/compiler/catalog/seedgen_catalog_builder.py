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

        endpoints: list[ApiEndpoint] = []
        module_names: list[str] = []

        endpoint_files = sorted(
            application_root.rglob("endpoint.py"),
        )

        for endpoint_file in endpoint_files:
            print(endpoint_file)

        for endpoint_file in endpoint_files:

            endpoint = SeedGenCatalogBuilder._build_endpoint(
                endpoint_file=endpoint_file,
                application_root=application_root,
            )

            endpoints.append(endpoint)

            if endpoint.module not in module_names:
                module_names.append(endpoint.module)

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

        relative = endpoint_file.relative_to(
            application_root,
        )

        method = relative.parent.name.upper()

        module = relative.parts[0]

        python_module = ".".join(
            relative.with_suffix("").parts,
        )

        route_info = EndpointRoute.from_file(
            endpoint_file,
            application_root,
        )

        return ApiEndpoint(
            filesystem_path=endpoint_file,
            python_module=python_module,
            method=method,
            route=route_info.prefix_route,
            module=module,
            module_route=module,
            resource_parts=route_info.resource_parts,
            path_parameters=route_info.path_parameters,
        )
