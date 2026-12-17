"""Retry helpers for transient Supercell API failures."""

import asyncio
from functools import wraps
from typing import Awaitable, Callable, ParamSpec, TypeVar

__all__ = ["with_retry_async"]

P = ParamSpec("P")
R = TypeVar("R")


def with_retry_async(
    *,
    on: tuple[type[Exception], ...],
    max_attempts: int = 3,
    base_delay: float = 1.0,
) -> Callable[[Callable[P, Awaitable[R]]], Callable[P, Awaitable[R]]]:
    """Retry an asynchronous function when selected exceptions are raised.

    The delay grows exponentially (``base_delay``, ``2 * base_delay``, ...).
    If the caught exception exposes a ``retry_after`` attribute with a truthy
    value, that delay is used instead; this lets HTTP 429 responses honour the
    server's ``Retry-After`` header.

    Args:
        on: Exception types that should trigger a retry.
        max_attempts: Total number of attempts, including the first one.
        base_delay: Initial delay between attempts in seconds.

    Returns:
        A decorator for an asynchronous function.
    """

    def decorator(func: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
        @wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(1, max_attempts + 1):
                try:
                    return await func(*args, **kwargs)
                except on as exc:
                    if attempt == max_attempts:
                        raise

                    retry_after = getattr(exc, "retry_after", None)
                    delay = (
                        retry_after
                        if retry_after is not None
                        else base_delay * (2 ** (attempt - 1))
                    )
                    await asyncio.sleep(float(delay))

            # The loop always returns or raises; this keeps type checkers happy.
            raise RuntimeError("retry loop exited without a result")

        return wrapper

    return decorator
