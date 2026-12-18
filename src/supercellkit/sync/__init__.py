"""Synchronous clients for the Supercell game APIs.

The synchronous clients mirror the asynchronous ones and are built on
:mod:`requests`. Every client creates its session lazily and can be used as a
context manager::

    from supercellkit.sync import BrawlStarsClient

    with BrawlStarsClient(token="...") as client:
        player = client.player_get("#2PP")

The same typed models, pagination helper, tag normalisation, exceptions and
retry policy are shared with the asynchronous package.
"""

from .brawl_stars import BrawlStarsClient
from .clash_of_clans import ClashOfClansClient, ClashofClansClient
from .clash_royale import ClashRoyalClient, ClashRoyaleClient

__all__ = [
    "BrawlStarsClient",
    "ClashOfClansClient",
    "ClashRoyalClient",
    "ClashRoyaleClient",
    "ClashofClansClient",
]
