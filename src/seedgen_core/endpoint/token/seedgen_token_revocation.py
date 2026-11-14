from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class SeedGenTokenRevocation:

    jti: str
    expires_at: datetime
