from dataclasses import dataclass, field
from typing import Any

from seedgen_core.foundation.data.seedgen_data import SeedGenData


@dataclass
class EndpointContext(SeedGenData):
    identity: dict[str, Any] = field(default_factory=dict)
    client: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict) -> "EndpointContext":
        return cls(
            identity=data.get("identity", {}),
            client=data.get("client", {}),
        )
