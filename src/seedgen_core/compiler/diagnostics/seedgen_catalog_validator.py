from seedgen_core.compiler.catalog.api_catalog import (
    ApiCatalog,
    GrammarDiagnostic,
)

VALID_HTTP_METHODS = {
    "GET",
    "POST",
    "PUT",
    "PATCH",
    "DELETE",
    "OPTIONS",
    "HEAD",
}


class SeedGenCatalogValidator:

    @staticmethod
    def validate(
        catalog: ApiCatalog,
    ) -> list[GrammarDiagnostic]:

        diagnostics: list[GrammarDiagnostic] = []

        seen = set()

        for endpoint in catalog.endpoints:

            # 1. Validate HTTP method
            if endpoint.method not in VALID_HTTP_METHODS:

                diagnostics.append(
                    GrammarDiagnostic(
                        endpoint_file=endpoint.filesystem_path,
                        message=(
                            f"Invalid HTTP method: {endpoint.method}. "
                            f"Must be one of: "
                            f"{', '.join(sorted(VALID_HTTP_METHODS))}."
                        ),
                    )
                )

            # 2. Validate path parameter syntax
            for part in endpoint.resource_parts:

                if part.startswith("_") != part.endswith("_"):

                    diagnostics.append(
                        GrammarDiagnostic(
                            endpoint_file=endpoint.filesystem_path,
                            message=(
                                f"Invalid path parameter syntax: '{part}'. "
                                "Path parameters must be defined using "
                                "the _param_ folder convention, representing "
                                "the {param} path parameter."
                            ),
                        )
                    )

            # 3. Validate duplicate endpoints
            key = (
                endpoint.module,
                endpoint.method,
                endpoint.route,
            )

            if key in seen:

                diagnostics.append(
                    GrammarDiagnostic(
                        endpoint_file=endpoint.filesystem_path,
                        message=(
                            f"Duplicate endpoint: "
                            f"{endpoint.method} {endpoint.route}."
                        ),
                    )
                )

            else:
                seen.add(key)

        return diagnostics
