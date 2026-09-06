from dataclasses import dataclass
from typing import Any

from seedgen_core.foundation.data.seedgen_data import SeedGenData


@dataclass
class ErrorDebugInformation(SeedGenData):

    debug_message: str | None = None
    debug_detail: Any | None = None
    origin: str | None = None
    file: str | None = None
    line: int | None = None
    full_file_path: str | None = None
    execution_stack: list[Any] | None = None
