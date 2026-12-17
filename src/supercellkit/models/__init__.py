"""Typed models returned by the Supercell API clients.

The models are built with Pydantic v2. Field names are snake_case in Python
while JSON payloads use the camelCase names documented by Supercell; the
``camelCase`` aliases are generated automatically from the field names (a few
fields override the alias explicitly). Unknown fields returned by the API are
silently ignored so new API additions do not break existing code.
"""

from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

__all__ = [
    "Cursors",
    "IconUrls",
    "ItemList",
    "PagedList",
    "SearchPaging",
    "SupercellModel",
]

T = TypeVar("T")


class SupercellModel(BaseModel):
    """Base model for all Supercell API payloads.

    Configures camelCase aliases (while still accepting snake_case field names),
    ignores unknown fields, and allows populating models by field name as well
    as by alias.
    """

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        extra="ignore",
    )


class Cursors(SupercellModel):
    """Cursor markers for paginated endpoints.

    Attributes:
        after: Marker used to request the next page.
        before: Marker used to request the previous page.
    """

    after: str | None = None
    before: str | None = None


class SearchPaging(SupercellModel):
    """Pagination metadata returned by list endpoints.

    Attributes:
        cursors: Cursor markers for adjacent pages.
    """

    cursors: Cursors


class PagedList(SupercellModel, Generic[T]):
    """Generic paginated list response.

    Attributes:
        items: Page items.
        paging: Pagination cursors for the neighbouring pages.
    """

    items: list[T]
    paging: SearchPaging


class ItemList(SupercellModel, Generic[T]):
    """Generic list response without a guaranteed pagination envelope.

    Some catalogue endpoints (leagues, labels, brawlers) return only
    ``{"items": [...]}``. ``paging`` is kept optional so the model also accepts
    payloads that happen to include it.

    Attributes:
        items: List items.
        paging: Optional pagination metadata.
    """

    items: list[T]
    paging: SearchPaging | None = None


class IconUrls(SupercellModel):
    """Set of icon URLs returned by the API.

    Attributes:
        small: Small icon URL.
        medium: Medium icon URL.
        large: Large icon URL.
    """

    small: str | None = None
    medium: str | None = None
    large: str | None = None
