from dataclasses import dataclass
from datetime import datetime
from datetime import timedelta

from seedgen_core.foundation.data.seedgen_data import SeedGenData


@dataclass
class Timestamp(SeedGenData):
    local_formatted: str | None = None
    local: datetime | None = None
    timezone: str | None = None
    utc: datetime | None = None
    offset: timedelta | None = None
