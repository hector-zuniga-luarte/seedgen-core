from datetime import datetime, timezone
from math import ceil
from typing import Any


class SeedGenRedisTokenStorage:

    def __init__(
        self,
        redis_client: Any,
        key_prefix: str = "seedgen:token:blacklist:",
    ):
        self._redis = redis_client
        self._key_prefix = key_prefix

    def _get_key(self, jti: str) -> str:
        return f"{self._key_prefix}{jti}"

    async def add(
        self,
        jti: str,
        expires_at: datetime,
    ) -> None:
        if not jti:
            raise ValueError("Token identifier cannot be empty.")

        if expires_at.tzinfo is None:
            raise ValueError("Token expiration must be timezone-aware.")

        remaining_time = (expires_at - datetime.now(timezone.utc)).total_seconds()

        if remaining_time <= 0:
            return

        ttl_ms = ceil(remaining_time * 1000)

        await self._redis.set(
            name=self._get_key(jti),
            value="1",
            px=ttl_ms,
        )

    async def contains(self, jti: str) -> bool:
        if not jti:
            raise ValueError("Token identifier cannot be empty.")

        return bool(await self._redis.exists(self._get_key(jti)))
