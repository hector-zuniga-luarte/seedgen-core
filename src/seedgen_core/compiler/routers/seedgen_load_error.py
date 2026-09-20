from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class SeedGenLoadError:

    endpoint_file: Path
    method: str
    route: str
    error: Exception
