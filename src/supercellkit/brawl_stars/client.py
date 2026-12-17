"""Asynchronous client for the Brawl Stars API."""

from .._internal.http_async import _BaseSupercellClient
from .._internal.params import _PaginationParams, _build_params
from .._internal.tags import normalize_tag
from ..models import brawl_stars as models

__all__ = ["BrawlStarsClient"]


class BrawlStarsClient(_BaseSupercellClient):
    """Asynchronous client for the official Brawl Stars API.

    The client must be used as an asynchronous context manager so the
    underlying :class:`aiohttp.ClientSession` is opened and closed correctly::

        async with BrawlStarsClient(token="...") as client:
            player = await client.player_get("#2PP")
    """

    BASE_URL = "https://api.brawlstars.com/v1"

    async def player_get(self, player_tag: str) -> models.Player:
        """Fetch a player's profile.

        Calls ``GET /players/{playerTag}``.

        Args:
            player_tag: Player tag, with or without the leading ``#``.

        Returns:
            The player profile.
        """

        player_tag = normalize_tag(player_tag)
        return await self._get(
            f"/players/{player_tag}",
            model=models.Player,
        )

    async def player_battle_log(
        self,
        player_tag: str,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.PlayerBattleLog:
        """Fetch a player's recent battle log.

        Calls ``GET /players/{playerTag}/battlelog``.

        Args:
            player_tag: Player tag, with or without the leading ``#``.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of battle log entries.
        """

        player_tag = normalize_tag(player_tag)
        params = _build_params(locals(), exclude={"player_tag"})
        return await self._get(
            f"/players/{player_tag}/battlelog",
            params=params,
            model=models.PlayerBattleLog,
        )

    async def club_get(self, club_tag: str) -> models.Club:
        """Fetch detailed information about a club.

        Calls ``GET /clubs/{clubTag}``.

        Args:
            club_tag: Club tag, with or without the leading ``#``.

        Returns:
            The club profile.
        """

        club_tag = normalize_tag(club_tag)
        return await self._get(
            f"/clubs/{club_tag}",
            model=models.Club,
        )

    async def club_members(
        self,
        club_tag: str,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.ClubMemberList:
        """Fetch the member list of a club.

        Calls ``GET /clubs/{clubTag}/members``.

        Args:
            club_tag: Club tag, with or without the leading ``#``.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of club members.
        """

        club_tag = normalize_tag(club_tag)
        params = _build_params(locals(), exclude={"club_tag"})
        return await self._get(
            f"/clubs/{club_tag}/members",
            params=params,
            model=models.ClubMemberList,
        )

    async def brawlers_list(self) -> models.BrawlerList:
        """Fetch the global catalogue of brawlers.

        Calls ``GET /brawlers``.

        Returns:
            The list of all brawlers.
        """

        return await self._get(
            "/brawlers",
            model=models.BrawlerList,
        )

    async def country_player_rankings(
        self,
        country_code: str,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.RankingPlayerList:
        """Fetch player rankings for a country.

        Calls ``GET /rankings/{countryCode}/players``.

        Args:
            country_code: Two-letter country code (``global`` is also accepted
                by the API).
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of ranked players.
        """

        params = _build_params(locals(), exclude={"country_code"})
        return await self._get(
            f"/rankings/{country_code}/players",
            params=params,
            model=models.RankingPlayerList,
        )

    async def country_club_rankings(
        self,
        country_code: str,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.RankingClubList:
        """Fetch club rankings for a country.

        Calls ``GET /rankings/{countryCode}/clubs``.

        Args:
            country_code: Two-letter country code (``global`` is also accepted
                by the API).
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of ranked clubs.
        """

        params = _build_params(locals(), exclude={"country_code"})
        return await self._get(
            f"/rankings/{country_code}/clubs",
            params=params,
            model=models.RankingClubList,
        )

    async def country_brawler_rankings(
        self,
        country_code: str,
        brawler_id: int,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.RankingBrawlerList:
        """Fetch brawler trophy rankings for a country.

        Calls ``GET /rankings/{countryCode}/brawlers/{brawlerId}``.

        Args:
            country_code: Two-letter country code (``global`` is also accepted
                by the API).
            brawler_id: Brawler identifier.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of ranked brawler players.
        """

        params = _build_params(
            locals(),
            exclude={"country_code", "brawler_id"},
        )
        return await self._get(
            f"/rankings/{country_code}/brawlers/{brawler_id}",
            params=params,
            model=models.RankingBrawlerList,
        )
