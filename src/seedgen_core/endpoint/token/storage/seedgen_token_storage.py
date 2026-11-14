from datetime import datetime
from typing import Protocol


class SeedGenTokenStorage(Protocol):

    async def add(
        self,
        jti: str,
        expires_at: datetime,
    ) -> None: ...

    async def contains(
        self,
        jti: str,
    ) -> bool: ...
