"""Asynchronous HTTP transport shared by all Supercell API clients."""

import json
from abc import ABC
from typing import Any, ClassVar, Self, TypeVar

import aiohttp
from pydantic import BaseModel, TypeAdapter

from . import errors
from .retry import with_retry_async

__all__ = ["_BaseSupercellClient"]

T = TypeVar("T")

#: A Pydantic model class or a type adapter for responses that are not objects.
ModelSpec = type[BaseModel] | TypeAdapter[Any]


class _BaseSupercellClient(ABC):
    """Base asynchronous client for the Supercell APIs.

    Subclasses provide :attr:`BASE_URL` and are meant to be used as
    asynchronous context managers::

        async with MyClient(token=...) as client:
            data = await client._get("/players/%2392")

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
        self._session: aiohttp.ClientSession | None = None

    @property
    def _headers(self) -> dict[str, str]:
        """Build the default request headers.

        Returns:
            Headers containing the bearer authorization token.
        """

        return {"Authorization": f"Bearer {self._token}"}

    def _url(self, path: str) -> str:
        """Join :attr:`BASE_URL` and a relative request path.

        ``aiohttp``'s ``base_url`` uses URL joining rules: a path beginning
        with ``/`` replaces the whole path of the base URL. Because every
        Supercell base URL contains a version prefix (``/v1``), joining
        ``/players`` would silently drop ``/v1``. Building the URL explicitly
        avoids that trap.

        Args:
            path: API path relative to :attr:`BASE_URL`.

        Returns:
            The absolute request URL.
        """

        return f"{self.BASE_URL.rstrip('/')}/{path.lstrip('/')}"

    async def __aenter__(self) -> Self:
        """Open the underlying HTTP session.

        Returns:
            The client instance itself.
        """

        self._session = aiohttp.ClientSession(
            headers=self._headers,
            timeout=aiohttp.ClientTimeout(total=self.timeout),
        )
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Close the underlying HTTP session.

        Args:
            exc_type: Exception type raised inside the context, if any.
            exc_val: Exception instance raised inside the context, if any.
            exc_tb: Traceback of the exception raised inside the context, if any.
        """

        await self.aclose()

    async def aclose(self) -> None:
        """Close the HTTP session if it is open.

        This is called automatically when leaving an ``async with`` block and
        is safe to call more than once.
        """

        if self._session is not None:
            await self._session.close()
            self._session = None

    def _parse(self, raw: bytes, model: ModelSpec | None) -> Any:
        """Validate a raw JSON response body with an optional Pydantic model.

        Pydantic's ``*_json`` methods parse JSON and build the model in one
        step (inside pydantic-core), avoiding the intermediate Python
        dictionary produced by ``aiohttp``'s ``response.json()``. When no model
        is requested the body is decoded with the standard library instead.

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

    @with_retry_async(on=errors.RETRYABLE, max_attempts=3)
    async def _request(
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
        up to three times. The request must be made inside an ``async with``
        block so that a session exists.

        Args:
            method: HTTP method, for example ``"GET"`` or ``"POST"``.
            path: API path relative to :attr:`BASE_URL`.
            params: Optional query-string parameters.
            json: Optional JSON request body.
            model: Optional Pydantic model used to validate the response.

        Returns:
            The decoded JSON body, or its validated model representation.

        Raises:
            RuntimeError: If the client is used outside of an ``async with``
                block.
            errors.NotFoundError: If the API responds with HTTP 404.
            errors.RateLimitError: If the API responds with HTTP 429 after all
                retry attempts.
            errors.SupercellAPIError: For any other known API error status.
            aiohttp.ClientResponseError: For unrecognized error statuses.
        """

        if self._session is None:
            raise RuntimeError(
                f"{type(self).__name__} used outside of 'async with'. "
                f"Use: async with {type(self).__name__}(token=...) as client: ..."
            )

        url = self._url(path)
        async with self._session.request(
            method,
            url,
            params=params,
            json=json,
        ) as resp:
            if 200 <= resp.status < 300:
                return self._parse(await resp.read(), model)

            try:
                body = await resp.json(content_type=None)
            except (aiohttp.ContentTypeError, ValueError):
                body = {}

            if not isinstance(body, dict):
                body = {}

            reason = body.get("reason", "")
            message = body.get("message", "")

            if resp.status == 404:
                raise errors.NotFoundError(path, resp.status, reason, message)
            if resp.status == 429:
                raise errors.RateLimitError(
                    resp.status,
                    reason,
                    message,
                    resp.headers.get("Retry-After"),
                )

            error_cls = errors._ERRORS.get(resp.status)
            if error_cls is not None:
                raise error_cls(resp.status, reason, message)

            resp.raise_for_status()
            raise aiohttp.ClientResponseError(
                resp.request_info,
                resp.history,
                status=resp.status,
                message=message or "unexpected response",
                headers=resp.headers,
            )

    async def _get(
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

        return await self._request("GET", path, params=params, model=model)

    async def _post(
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

        return await self._request(
            "POST",
            path,
            params=params,
            json=json,
            model=model,
        )
