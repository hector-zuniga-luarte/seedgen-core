from datetime import datetime, timezone


class SeedGenMemoryTokenStorage:

    def __init__(self):
        self._tokens: dict[str, datetime] = {}

    async def add(
        self,
        jti: str,
        expires_at: datetime,
    ) -> None:
        if not jti:
            raise ValueError("Token identifier cannot be empty.")

        if expires_at.tzinfo is None:
            raise ValueError("Token expiration must be timezone-aware.")

        if expires_at <= datetime.now(timezone.utc):
            return

        self._tokens[jti] = expires_at

    async def contains(self, jti: str) -> bool:
        expires_at = self._tokens.get(jti)

        if expires_at is None:
            return False

        if expires_at <= datetime.now(timezone.utc):
            del self._tokens[jti]
            return False

        return True
