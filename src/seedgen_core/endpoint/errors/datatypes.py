from enum import Enum
from typing import TypedDict


class ErrorType(str, Enum):
    LOGICAL = "LOGICAL"
    TECHNICAL = "TECHNICAL"


class ExceptionStackItem(TypedDict):
    level: int
    file: str
    module: str
    function: str
    line: int
    instruction: str | None
