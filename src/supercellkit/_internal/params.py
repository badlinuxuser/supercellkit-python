"""Helpers for building query-string parameters for the Supercell APIs.

Public client methods accept Python-style ``snake_case`` arguments, while the
Supercell APIs expect ``camelCase`` query parameters (for example
``location_id`` becomes ``locationId``). This module converts the names and
validates the shared pagination contract:

* ``limit`` must be a positive integer;
* ``after`` and ``before`` are mutually exclusive.

Paginated methods accept a single ``pagination`` mapping instead of repeating
``limit``, ``after`` and ``before`` in every signature.
"""

from typing import Any, Collection, Mapping, TypedDict

from pydantic.alias_generators import to_camel

__all__ = ["_PaginationParams", "_build_params"]

_PAGINATION_KEYS = frozenset({"limit", "after", "before"})


class _PaginationParams(TypedDict, total=False):
    """Pagination query parameters accepted by list endpoints.

    Supercell list endpoints accept ``limit`` together with either ``after``
    (next page) or ``before`` (previous page). Passing both cursors at the same
    time is rejected by the API, so it is rejected locally as well.

    Attributes:
        limit: Maximum number of items to return. Must be positive.
        after: Cursor returned by a previous response for the next page.
        before: Cursor returned by a previous response for the previous page.
    """

    limit: int
    after: str
    before: str


def _validate_pagination(pagination: Mapping[str, Any]) -> dict[str, Any]:
    """Validate pagination values and drop empty ones.

    Args:
        pagination: Mapping with optional ``limit``, ``after`` and ``before``.

    Returns:
        A clean query dictionary.

    Raises:
        ValueError: If an unknown key is used, ``limit`` is not positive, or
            both cursors are provided.
    """

    unknown = set(pagination) - _PAGINATION_KEYS
    if unknown:
        names = ", ".join(sorted(unknown))
        raise ValueError(f"unknown pagination parameter(s): {names}")

    limit = pagination.get("limit")
    if limit is not None:
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
            raise ValueError("limit must be a positive integer")

    after = pagination.get("after")
    before = pagination.get("before")
    if after and before:
        raise ValueError("after and before are mutually exclusive")

    query: dict[str, Any] = {}
    if limit is not None:
        query["limit"] = limit
    if after:
        query["after"] = after
    if before:
        query["before"] = before
    return query


def _build_params(
    local_vars: Mapping[str, Any],
    *,
    exclude: Collection[str] = (),
) -> dict[str, Any]:
    """Build a query dictionary from a method's ``locals()``.

    ``None`` values and the implicit ``self`` argument are skipped, keys are
    converted from ``snake_case`` to ``camelCase``, and a nested
    ``pagination`` mapping is expanded into ``limit``/``after``/``before``
    query parameters.

    Args:
        local_vars: Usually ``locals()`` from a client method.
        exclude: Names that belong to the request path rather than the query
            string (for example ``clan_tag`` or ``location_id``).

    Returns:
        Query parameters ready to be passed to
        :meth:`aiohttp.ClientSession.request`.

    Raises:
        TypeError: If ``pagination`` is not a mapping.
        ValueError: If the pagination arguments are invalid.
    """

    cleaned = {
        key: value
        for key, value in local_vars.items()
        if key != "self" and key not in exclude and value is not None
    }

    pagination = cleaned.pop("pagination", None)

    params: dict[str, Any] = {
        to_camel(key): value for key, value in cleaned.items()
    }

    if pagination is not None:
        if not isinstance(pagination, Mapping):
            raise TypeError("pagination must be a mapping")
        params.update(_validate_pagination(pagination))

    return params
