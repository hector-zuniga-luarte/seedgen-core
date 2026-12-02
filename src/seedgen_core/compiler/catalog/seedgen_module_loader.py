from pathlib import Path
import importlib.util

from seedgen_core.compiler.catalog.catalog_module import CatalogModule


class SeedGenModuleLoader:

    @staticmethod
    def load(
        modules_dir: Path,
        module_names: list[str],
    ) -> list[CatalogModule]:

        modules: list[CatalogModule] = []

        for module_name in sorted(module_names):

            module_file = modules_dir / module_name / "_resources" / "module.py"

            module_rel = f"{module_name}/_resources/module.py"

            if module_file.exists():

                spec = importlib.util.spec_from_file_location(
                    f"{module_name}._resources.module",
                    module_file,
                )

                resource_module = importlib.util.module_from_spec(
                    spec,
                )

                spec.loader.exec_module(
                    resource_module,
                )

                metadata = resource_module.module

                modules.append(
                    CatalogModule(
                        name=module_name,
                        title=metadata.title,
                        description=metadata.description,
                    )
                )

            else:

                modules.append(
                    CatalogModule(
                        name=module_name,
                        title=module_name.replace(
                            "_",
                            " ",
                        ).title(),
                        description=(
                            f"Module {module_name}. "
                            "[WARNING] Metadata OpenAPI not created. "
                            f"Must be created: {module_rel}"
                        ),
                    )
                )

        return modules
