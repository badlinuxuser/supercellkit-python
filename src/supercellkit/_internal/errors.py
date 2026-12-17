"""Exceptions raised by :mod:`supercellkit`.

Every error inherits from :class:`SupercellAPIError` and keeps the HTTP status
code together with the ``reason``/``message`` fields returned by the Supercell
API, so callers can react to failures without parsing error strings.
"""

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

__all__ = [
    "AuthError",
    "BadRequestError",
    "MaintenanceError",
    "NotFoundError",
    "RateLimitError",
    "RETRYABLE",
    "ServerError",
    "SupercellAPIError",
]


class SupercellAPIError(Exception):
    """Base exception for all Supercell API errors.

    Args:
        status: HTTP status code returned by the API.
        reason: Machine-readable error reason, for example ``accessDenied``.
        message: Human-readable error description.
    """

    def __init__(self, status: int, reason: str = "", message: str = ""):
        self.status = status
        self.reason = reason
        self.message = message

        super().__init__(
            f"[{status}] {reason}: {message}" if reason else f"[{status}]: {message}"
        )


class BadRequestError(SupercellAPIError):
    """Raised when the API rejects the request as malformed (HTTP 400)."""


class AuthError(SupercellAPIError):
    """Raised when the API token is missing or invalid (HTTP 401/403)."""


class NotFoundError(SupercellAPIError):
    """Raised when the requested resource does not exist (HTTP 404).

    Args:
        path: Requested API path, kept for easier debugging.
        status: HTTP status code, ``404`` by default.
        reason: Machine-readable error reason returned by the API.
        message: Human-readable error description; falls back to a message
            built from ``path`` when the API sends nothing.
    """

    def __init__(
        self,
        path: str,
        status: int = 404,
        reason: str = "",
        message: str = "",
    ):
        self.path = path
        super().__init__(status, reason, message or f"Not found: {path}")


def _parse_retry_after(value: str | None) -> float | None:
    """Parse a ``Retry-After`` header into seconds.

    The HTTP specification allows both a number of seconds and an HTTP date.
    Supercell normally sends seconds, but dates are handled as well so a
    standards-compliant proxy cannot break the retry logic.

    Args:
        value: Raw ``Retry-After`` header value, if present.

    Returns:
        Delay in seconds, or ``None`` when the header is absent or invalid.
    """

    if not value:
        return None

    try:
        return max(0.0, float(value))
    except ValueError:
        pass

    try:
        retry_at = parsedate_to_datetime(value)
    except (TypeError, ValueError, OverflowError):
        return None

    if retry_at.tzinfo is None:
        retry_at = retry_at.replace(tzinfo=timezone.utc)

    return max(0.0, (retry_at - datetime.now(timezone.utc)).total_seconds())


class RateLimitError(SupercellAPIError):
    """Raised when the API rate limit is exceeded (HTTP 429).

    Args:
        status: HTTP status code returned by the API.
        reason: Machine-readable error reason returned by the API.
        message: Human-readable error description.
        retry_after: Raw value of the ``Retry-After`` response header, if any.
            Stored as :attr:`retry_after` in seconds, or ``None`` when absent.
    """

    def __init__(
        self,
        status: int,
        reason: str = "",
        message: str = "",
        retry_after: str | None = None,
    ):
        self.retry_after = _parse_retry_after(retry_after)
        super().__init__(status, reason, message)


class ServerError(SupercellAPIError):
    """Raised when the API fails on its side (HTTP 500)."""


class MaintenanceError(SupercellAPIError):
    """Raised when the API is temporarily down for maintenance (HTTP 503)."""


#: Errors that are safe to retry after a short delay.
RETRYABLE: tuple[type[SupercellAPIError], ...] = (
    RateLimitError,
    ServerError,
    MaintenanceError,
)

#: Backwards-compatible private alias.
_RETRYABLE = RETRYABLE

#: Mapping of HTTP status codes to the exceptions used to report them.
_ERRORS: dict[int, type[SupercellAPIError]] = {
    400: BadRequestError,
    401: AuthError,
    403: AuthError,
    500: ServerError,
    503: MaintenanceError,
}
