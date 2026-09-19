import importlib.util

from fastapi import APIRouter

from seedgen_core.compiler.catalog.api_catalog import ApiCatalog
from seedgen_core.compiler.catalog.api_catalog import GrammarDiagnostic
from seedgen_core.compiler.routers.endpoint_route import EndpointRoute


class SeedGenRouterLoader:

    @staticmethod
    def load(
        catalog: ApiCatalog,
        diagnostics: list[GrammarDiagnostic],
    ) -> list[APIRouter]:

        routers = []

        module_metadata = {module.name: module for module in catalog.modules}

        print()
        print("=" * 60)
        print(" seedGen Router Loader")
        print("=" * 60)
        print()

        print("[INFO] Analizando routers registrados...")
        print(f"[INFO] routers encontrados: {len(catalog.endpoints)}")
        print()

        invalid_files = {diagnostic.endpoint_file for diagnostic in diagnostics}

        for index, endpoint in enumerate(
            catalog.endpoints,
            start=1,
        ):

            endpoint_diagnostics = [
                diagnostic
                for diagnostic in diagnostics
                if diagnostic.endpoint_file == endpoint.filesystem_path
            ]

            if endpoint.filesystem_path in invalid_files:

                print(
                    f"[REJECT] endpoint {index}: " f"{endpoint.method} {endpoint.route}"
                )

                for diagnostic in endpoint_diagnostics:
                    print(f"         └─ Error: {diagnostic.message}")

                print()

                continue

            try:

                spec = importlib.util.spec_from_file_location(
                    endpoint.python_module,
                    endpoint.filesystem_path,
                )

                endpoint_module = importlib.util.module_from_spec(spec)

                module_route = EndpointRoute.module_route(
                    endpoint.module,
                )

                spec.loader.exec_module(endpoint_module)

                metadata = module_metadata.get(
                    endpoint.module,
                )

                if metadata:
                    for route in endpoint_module.router.routes:
                        if not route.tags:
                            route.tags = [metadata.title]

                router = APIRouter(
                    prefix=module_route,
                )

                router.include_router(
                    endpoint_module.router,
                )

                routers.append(router)

                print(f"[LOAD] router {index}: " f"{endpoint.method} {endpoint.route}")

            except Exception as error:

                print(f"[ERROR] router {index}: " f"{endpoint.method} {endpoint.route}")

                print(f"         └─ " f"{type(error).__name__}: {error}")

                print()

        print()
        print("=" * 60)
        print(" Router loader summary")
        print("=" * 60)
        print()
        print(f" Routers encontrados  : {len(catalog.endpoints)}")
        print(f" Routers cargados     : {len(routers)}")
        print(f" Routers rechazados   : " f"{len(catalog.endpoints) - len(routers)}")
        print()
        print("=" * 60)

        return routers
