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

            # 1. Validación método HTTP
            if endpoint.method not in VALID_HTTP_METHODS:

                diagnostics.append(
                    GrammarDiagnostic(
                        endpoint_file=endpoint.filesystem_path,
                        message=(
                            f"Método HTTP inválido: {endpoint.method}. "
                            f"Debe ser uno de los siguientes: "
                            f"{', '.join(sorted(VALID_HTTP_METHODS))}."
                        ),
                    )
                )

            # 2. Validación expresión parámetros
            for part in endpoint.resource_parts:

                if part.startswith("_") != part.endswith("_"):

                    diagnostics.append(
                        GrammarDiagnostic(
                            endpoint_file=endpoint.filesystem_path,
                            message=(
                                f"Parámetro mal formado: '{part}'. "
                                "Las carpetas que representan path params "
                                "deben definirse como _param_ ya que "
                                "representa la cadena {param} en el respectivo path."
                            ),
                        )
                    )

            # 3. Endpoint duplicado
            key = (
                endpoint.method,
                endpoint.route,
            )

            if key in seen:

                diagnostics.append(
                    GrammarDiagnostic(
                        endpoint_file=endpoint.filesystem_path,
                        message=(
                            f"Endpoint duplicado: "
                            f"{endpoint.method} {endpoint.route}"
                        ),
                    )
                )

            else:
                seen.add(key)

        return diagnostics
