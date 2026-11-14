from datetime import datetime

from seedgen_core.endpoint.token.storage.seedgen_token_storage import (
    SeedGenTokenStorage,
)


class SeedGenTokenBlacklist:

    def __init__(self, storage: SeedGenTokenStorage):
        self._storage = storage

    async def revoke(
        self,
        jti: str,
        expires_at: datetime,
    ) -> None:
        if not jti:
            raise ValueError("Token identifier cannot be empty.")

        if expires_at.tzinfo is None:
            raise ValueError("Token expiration must be timezone-aware.")

        await self._storage.add(jti, expires_at)

    async def is_revoked(self, jti: str) -> bool:
        if not jti:
            raise ValueError("Token identifier cannot be empty.")

        return await self._storage.contains(jti)
