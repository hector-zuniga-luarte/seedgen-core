import asyncio
import functools
import time

from collections.abc import Awaitable
from typing import Any
from typing import Callable


def at_least(
    *,
    min_duration_ms: int,
) -> Callable[
    [Callable[..., Awaitable[Any]]],
    Callable[..., Awaitable[Any]],
]:
    """
    Ensures that an asynchronous operation takes at least the specified
    amount of time to complete.

    This can help prevent execution-time differences from revealing
    sensitive information, particularly in unauthenticated endpoints.

    The decorator is independent of the endpoint implementation and does
    not depend on HTTP, persistence, authentication, or other application
    infrastructure.
    """

    def decorator(
        func: Callable[..., Awaitable[Any]],
    ) -> Callable[..., Awaitable[Any]]:

        @functools.wraps(func)
        async def wrapper(*args, **kwargs) -> Any:

            start = time.perf_counter()

            try:
                return await func(*args, **kwargs)

            finally:
                elapsed_ms = (time.perf_counter() - start) * 1000

                remaining_ms = min_duration_ms - elapsed_ms

                if remaining_ms > 0:
                    await asyncio.sleep(
                        remaining_ms / 1000,
                    )

        return wrapper

    return decorator
