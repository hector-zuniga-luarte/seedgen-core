from dataclasses import dataclass, field
from typing import Any

from seedgen_core.foundation.data.seedgen_data import SeedGenData


@dataclass
class SharedContext(SeedGenData):

    data: dict[str, Any] = field(
        default_factory=dict,
    )
