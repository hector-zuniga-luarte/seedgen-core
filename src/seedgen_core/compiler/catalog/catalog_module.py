from dataclasses import dataclass


@dataclass(slots=True)
class CatalogModule:

    title: str
    description: str
    name: str = ""

    def to_openapi_tag(self) -> dict[str, str]:
        return {
            "name": self.title,
            "description": self.description,
        }
