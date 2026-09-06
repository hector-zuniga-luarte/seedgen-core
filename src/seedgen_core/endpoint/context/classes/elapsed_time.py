from dataclasses import dataclass

from seedgen_core.foundation.data.seedgen_data import SeedGenData


@dataclass
class ElapsedTime(SeedGenData):
    value: float = 0
    unit: str = "ms"
