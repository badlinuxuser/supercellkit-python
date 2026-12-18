"""Asynchronous and synchronous clients for the Supercell game APIs.

Two client families are available:

* :mod:`supercellkit` / ``supercellkit.clash_royale``, ``brawl_stars`` and
  ``clash_of_clans`` — asynchronous clients built on :mod:`aiohttp`;
* :mod:`supercellkit.sync` — blocking clients built on :mod:`requests` with the
  same methods, models and error handling.

Both families share the Pydantic models in :mod:`supercellkit.models`, the
:class:`PaginationParams` helper, tag normalisation and typed exceptions.
"""

from ._internal.errors import (
    AuthError,
    BadRequestError,
    MaintenanceError,
    NotFoundError,
    RateLimitError,
    ServerError,
    SupercellAPIError,
)
from ._internal.params import _PaginationParams as PaginationParams
from .brawl_stars import BrawlStarsClient
from .clash_of_clans import ClashOfClansClient, ClashofClansClient
from .clash_royale import ClashRoyalClient, ClashRoyaleClient
from .sync import (
    BrawlStarsClient as SyncBrawlStarsClient,
    ClashOfClansClient as SyncClashOfClansClient,
    ClashRoyaleClient as SyncClashRoyaleClient,
)

__title__ = "supercellkit"
__version__ = "0.1.0"
__author__ = "ifuckingjoke"
__license__ = "MIT"
__url__ = "https://github.com/ifuckingjoke/supercellkit"

__all__ = [
    "AuthError",
    "BadRequestError",
    "BrawlStarsClient",
    "ClashOfClansClient",
    "ClashRoyalClient",
    "ClashRoyaleClient",
    "ClashofClansClient",
    "MaintenanceError",
    "NotFoundError",
    "PaginationParams",
    "RateLimitError",
    "ServerError",
    "SupercellAPIError",
    "SyncBrawlStarsClient",
    "SyncClashOfClansClient",
    "SyncClashRoyaleClient",
]
