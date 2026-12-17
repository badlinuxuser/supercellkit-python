"""Asynchronous and synchronous clients for the Supercell game APIs.

The asynchronous clients for Clash Royale, Brawl Stars and Clash of Clans are
available now. The synchronous client package is a placeholder and is planned
for version 2.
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
from .clash_of_clans import ClashOfClansClient
from .clash_royale import ClashRoyalClient, ClashRoyaleClient

__version__ = "0.1.0"

__all__ = [
    "AuthError",
    "BadRequestError",
    "BrawlStarsClient",
    "ClashOfClansClient",
    "ClashRoyalClient",
    "ClashRoyaleClient",
    "MaintenanceError",
    "NotFoundError",
    "PaginationParams",
    "RateLimitError",
    "ServerError",
    "SupercellAPIError",
]
