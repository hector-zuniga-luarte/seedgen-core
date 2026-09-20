from dataclasses import dataclass
from typing import TypeAlias
from typing import Any

PersistResult: TypeAlias = dict[str, Any]
RespondResult: TypeAlias = dict[str, Any]


@dataclass
class ProcessResult:
    persist: PersistResult
    respond: RespondResult
