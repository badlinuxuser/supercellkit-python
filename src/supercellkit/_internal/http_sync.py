"""Synchronous HTTP transport shared by all Supercell API clients."""

import json
from abc import ABC
from typing import Any, ClassVar, Self

import requests
from pydantic import BaseModel, TypeAdapter

from . import errors
from .retry import with_retry_sync

__all__ = ["_BaseSupercellClient"]

#: A Pydantic model class or a type adapter for responses that are not objects.
ModelSpec = type[BaseModel] | TypeAdapter[Any]


class _BaseSupercellClient(ABC):
    """Base synchronous client for the Supercell APIs.

    Subclasses provide :attr:`BASE_URL`. A client can be used directly or as a
    context manager::

        client = MyClient(token=...)
        player = client.player_get("#2PP")

        with MyClient(token=...) as client:
            player = client.player_get("#2PP")

    Args:
        token: Supercell API token used for bearer authentication.
        timeout: Total request timeout in seconds.
    """

    #: Base URL of the API, for example ``https://api.brawlstars.com/v1``.
    BASE_URL: ClassVar[str] = ""

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        if not cls.BASE_URL:
            raise TypeError(f"{cls.__name__} must define a non-empty BASE_URL")

    def __init__(self, token: str, *, timeout: float = 10.0):
        if not token:
            raise ValueError("token must not be empty")

        self._token = token
        self.timeout = timeout
        self._session: requests.Session | None = None

    @property
    def _headers(self) -> dict[str, str]:
        """Build the default request headers.

        Returns:
            Headers containing the bearer authorization token.
        """

        return {"Authorization": f"Bearer {self._token}"}

    def _get_session(self) -> requests.Session:
        """Return the HTTP session, creating it lazily on first use.

        Returns:
            The underlying :class:`requests.Session`.
        """

        if self._session is None:
            self._session = requests.Session()
        return self._session

    def _url(self, path: str) -> str:
        """Join :attr:`BASE_URL` and a relative request path.

        Args:
            path: API path relative to :attr:`BASE_URL`.

        Returns:
            The absolute request URL.
        """

        return f"{self.BASE_URL.rstrip('/')}/{path.lstrip('/')}"

    def __enter__(self) -> Self:
        """Open the underlying HTTP session.

        Returns:
            The client instance itself.
        """

        self._get_session()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Close the underlying HTTP session."""

        self.close()

    def close(self) -> None:
        """Close the HTTP session if it is open.

        This is called automatically when leaving a ``with`` block and is safe
        to call more than once.
        """

        if self._session is not None:
            self._session.close()
            self._session = None

    def _parse(self, raw: bytes, model: ModelSpec | None) -> Any:
        """Validate a raw JSON response body with an optional Pydantic model.

        Args:
            raw: Raw response body bytes.
            model: Pydantic model class or :class:`pydantic.TypeAdapter`.

        Returns:
            The validated model, or the decoded JSON payload when ``model`` is
            ``None``.
        """

        if model is None:
            return json.loads(raw)
        if isinstance(model, type):
            return model.model_validate_json(raw)
        return model.validate_json(raw)

    @with_retry_sync(on=errors.RETRYABLE, max_attempts=3)
    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
        model: ModelSpec | None = None,
    ) -> Any:
        """Perform an HTTP request against the API.

        Transient failures (HTTP 429, 500 and 503) are retried automatically
        up to three times.

        Args:
            method: HTTP method, for example ``"GET"`` or ``"POST"``.
            path: API path relative to :attr:`BASE_URL`.
            params: Optional query-string parameters.
            json: Optional JSON request body.
            model: Optional Pydantic model used to validate the response.

        Returns:
            The decoded JSON body, or its validated model representation.

        Raises:
            errors.NotFoundError: If the API responds with HTTP 404.
            errors.RateLimitError: If the API responds with HTTP 429 after all
                retry attempts.
            errors.SupercellAPIError: For any other known API error status.
            requests.HTTPError: For unrecognized error statuses.
        """

        response = self._get_session().request(
            method,
            self._url(path),
            params=params,
            json=json,
            headers=self._headers,
            timeout=self.timeout,
        )

        if 200 <= response.status_code < 300:
            return self._parse(response.content, model)

        try:
            body = response.json()
        except (requests.exceptions.JSONDecodeError, ValueError):
            body = {}

        if not isinstance(body, dict):
            body = {}

        reason = body.get("reason", "")
        message = body.get("message", "")

        if response.status_code == 404:
            raise errors.NotFoundError(
                path,
                response.status_code,
                reason,
                message,
            )
        if response.status_code == 429:
            raise errors.RateLimitError(
                response.status_code,
                reason,
                message,
                response.headers.get("Retry-After"),
            )

        error_cls = errors._ERRORS.get(response.status_code)
        if error_cls is not None:
            raise error_cls(response.status_code, reason, message)

        response.raise_for_status()
        raise requests.HTTPError(
            message or "unexpected response",
            response=response,
        )

    def _get(
        self,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        model: ModelSpec | None = None,
    ) -> Any:
        """Perform a GET request.

        Args:
            path: API path relative to :attr:`BASE_URL`.
            params: Optional query-string parameters.
            model: Optional Pydantic model used to validate the response.

        Returns:
            The decoded JSON body, or its validated model representation.
        """

        return self._request("GET", path, params=params, model=model)

    def _post(
        self,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
        model: ModelSpec | None = None,
    ) -> Any:
        """Perform a POST request.

        Args:
            path: API path relative to :attr:`BASE_URL`.
            params: Optional query-string parameters.
            json: Optional JSON request body.
            model: Optional Pydantic model used to validate the response.

        Returns:
            The decoded JSON body, or its validated model representation.
        """

        return self._request(
            "POST",
            path,
            params=params,
            json=json,
            model=model,
        )
