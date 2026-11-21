from dataclasses import dataclass
from typing import Any

from seedgen_core.foundation.data.seedgen_data import SeedGenData


@dataclass
class EndpointContext(SeedGenData):
    identity: dict[str, Any] | None = None
    client: dict[str, Any] | None = None
    shared: dict[str, Any] | None = None
    trace: bool = False
    environment: str | None = "[env]"

    @classmethod
    def from_dict(cls, data: dict) -> "EndpointContext":
        return cls(
            identity=data.get("identity"),
            client=data.get("client"),
            shared=data.get("shared"),
            trace=data.get("trace", False),
            environment=data.get("environment"),
        )
