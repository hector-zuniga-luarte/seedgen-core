from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class RouteInfo:

    route: str
    prefix_route: str
    resource_parts: list[str]
    path_parameters: list[str]


class EndpointRoute:

    @staticmethod
    def module_route(
        module_name: str,
    ) -> str:

        return "/" + EndpointRoute._to_route_part(module_name)

    @staticmethod
    def _to_route_part(
        part: str,
    ) -> str:

        if part.startswith("_") and part.endswith("_"):
            return "{" + part[1:-1] + "}"

        return part.replace("_", "-")

    @staticmethod
    def route(
        file: str,
        application_root: Path,
    ) -> str:

        return EndpointRoute.from_file(
            Path(file),
            application_root,
        ).route

    @staticmethod
    def prefix_route(
        file: str,
        application_root: Path,
    ) -> str:

        return EndpointRoute.from_file(
            Path(file),
            application_root,
        ).prefix_route

    @staticmethod
    def from_file(
        endpoint_file: Path,
        application_root: Path,
    ) -> RouteInfo:

        relative = endpoint_file.relative_to(
            application_root,
        )

        parts = list(relative.parts)

        parts.pop()  # endpoint.py
        parts.pop()  # get/post/put/delete

        resource_parts = parts.copy()

        route_parts: list[str] = []
        path_parameters: list[str] = []

        for part in parts:

            route_part = EndpointRoute._to_route_part(part)

            route_parts.append(route_part)

            if route_part.startswith("{"):
                path_parameters.append(part[1:-1])

        # Determinamos si es una ruta raíz para evitar /endpoint/
        # y el redirect 307 de FastAPI.
        is_root = len(resource_parts) == 1

        prefix_route = "/" + "/".join(route_parts)

        if is_root:
            route = ""
        else:
            route = "/" + "/".join(route_parts[1:])

        return RouteInfo(
            route=route,
            prefix_route=prefix_route,
            resource_parts=resource_parts,
            path_parameters=path_parameters,
        )
