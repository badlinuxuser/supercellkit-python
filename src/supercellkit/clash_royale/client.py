"""Asynchronous client for the Clash Royale API."""

from pydantic import TypeAdapter

from .._internal.http_async import _BaseSupercellClient
from .._internal.params import _PaginationParams, _build_params
from .._internal.tags import normalize_tag
from ..models import clash_royale as models

__all__ = ["ClashRoyaleClient", "ClashRoyalClient"]

_BATTLE_LOG_ADAPTER = TypeAdapter(list[models.BattleLogEntry])


class ClashRoyaleClient(_BaseSupercellClient):
    """Asynchronous client for the official Clash Royale API.

    The client must be used as an asynchronous context manager so the
    underlying :class:`aiohttp.ClientSession` is opened and closed correctly::

        async with ClashRoyaleClient(token="...") as client:
            player = await client.player_get("#2PP")
    """

    BASE_URL = "https://api.clashroyale.com/v1"

    async def clans_list(
        self,
        *,
        name: str | None = None,
        location_id: int | None = None,
        min_members: int | None = None,
        max_members: int | None = None,
        min_score: int | None = None,
        max_score: int | None = None,
        pagination: _PaginationParams | None = None,
    ) -> models.ClanSearchResult:
        """Search clans by name, location and/or member/score ranges.

        Calls ``GET /clans``.

        Args:
            name: Clan name fragment to search for.
            location_id: Restrict results to a location identifier.
            min_members: Minimum number of clan members.
            max_members: Maximum number of clan members.
            min_score: Minimum clan score.
            max_score: Maximum clan score.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of matching clans.
        """

        params = _build_params(locals())
        return await self._get(
            "/clans",
            params=params,
            model=models.ClanSearchResult,
        )

    async def clan_get(self, clan_tag: str) -> models.Clan:
        """Fetch detailed information about a clan.

        Calls ``GET /clans/{clanTag}``.

        Args:
            clan_tag: Clan tag, with or without the leading ``#``.

        Returns:
            The clan profile.
        """

        clan_tag = normalize_tag(clan_tag)
        return await self._get(
            f"/clans/{clan_tag}",
            model=models.Clan,
        )

    async def clan_members(
        self,
        clan_tag: str,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.ClanMemberList:
        """Fetch the member list of a clan.

        Calls ``GET /clans/{clanTag}/members``.

        Args:
            clan_tag: Clan tag, with or without the leading ``#``.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of clan members.
        """

        clan_tag = normalize_tag(clan_tag)
        params = _build_params(locals(), exclude={"clan_tag"})
        return await self._get(
            f"/clans/{clan_tag}/members",
            params=params,
            model=models.ClanMemberList,
        )

    async def clan_war_log(
        self,
        clan_tag: str,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.WarLog:
        """Fetch the war log of a clan.

        Calls ``GET /clans/{clanTag}/warlog``.

        Args:
            clan_tag: Clan tag, with or without the leading ``#``.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of historical wars.
        """

        clan_tag = normalize_tag(clan_tag)
        params = _build_params(locals(), exclude={"clan_tag"})
        return await self._get(
            f"/clans/{clan_tag}/warlog",
            params=params,
            model=models.WarLog,
        )

    async def clan_current_war(self, clan_tag: str) -> models.WarCurrent:
        """Fetch the current clan war of a clan.

        Calls ``GET /clans/{clanTag}/currentwar``.

        Args:
            clan_tag: Clan tag, with or without the leading ``#``.

        Returns:
            The current war state.
        """

        clan_tag = normalize_tag(clan_tag)
        return await self._get(
            f"/clans/{clan_tag}/currentwar",
            model=models.WarCurrent,
        )

    async def clan_current_river_race(self, clan_tag: str) -> models.RiverRace:
        """Fetch the current river race of a clan.

        Calls ``GET /clans/{clanTag}/currentriverrace``.

        Args:
            clan_tag: Clan tag, with or without the leading ``#``.

        Returns:
            The current river race state.
        """

        clan_tag = normalize_tag(clan_tag)
        return await self._get(
            f"/clans/{clan_tag}/currentriverrace",
            model=models.RiverRace,
        )

    async def clan_river_race_log(
        self,
        clan_tag: str,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.RiverRaceLog:
        """Fetch the river race history of a clan.

        Calls ``GET /clans/{clanTag}/riverracelog``.

        Args:
            clan_tag: Clan tag, with or without the leading ``#``.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of historical river races.
        """

        clan_tag = normalize_tag(clan_tag)
        params = _build_params(locals(), exclude={"clan_tag"})
        return await self._get(
            f"/clans/{clan_tag}/riverracelog",
            params=params,
            model=models.RiverRaceLog,
        )

    async def player_get(self, player_tag: str) -> models.PlayerDetail:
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
            model=models.PlayerDetail,
        )

    async def player_upcoming_chests(
        self,
        player_tag: str,
    ) -> models.ChestList:
        """Fetch the upcoming chests of a player.

        Calls ``GET /players/{playerTag}/upcomingchests``.

        Args:
            player_tag: Player tag, with or without the leading ``#``.

        Returns:
            The list of upcoming chests.
        """

        player_tag = normalize_tag(player_tag)
        return await self._get(
            f"/players/{player_tag}/upcomingchests",
            model=models.ChestList,
        )

    async def player_battle_log(
        self,
        player_tag: str,
    ) -> list[models.BattleLogEntry]:
        """Fetch a player's recent battle log.

        Calls ``GET /players/{playerTag}/battlelog``. Unlike the other list
        endpoints, the API returns a bare JSON array here.

        Args:
            player_tag: Player tag, with or without the leading ``#``.

        Returns:
            The player's recent battle log entries.
        """

        player_tag = normalize_tag(player_tag)
        return await self._get(
            f"/players/{player_tag}/battlelog",
            model=_BATTLE_LOG_ADAPTER,
        )

    async def tournaments_list(
        self,
        *,
        name: str | None = None,
        pagination: _PaginationParams | None = None,
    ) -> models.TournamentSearchResult:
        """Search open tournaments by name.

        Calls ``GET /tournaments``.

        Args:
            name: Tournament name fragment to search for.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of matching tournaments.
        """

        params = _build_params(locals())
        return await self._get(
            "/tournaments",
            params=params,
            model=models.TournamentSearchResult,
        )

    async def tournament_get(
        self,
        tournament_tag: str,
    ) -> models.TournamentDetail:
        """Fetch detailed information about a tournament.

        Calls ``GET /tournaments/{tournamentTag}``.

        Args:
            tournament_tag: Tournament tag, with or without the leading ``#``.

        Returns:
            The tournament details.
        """

        tournament_tag = normalize_tag(tournament_tag)
        return await self._get(
            f"/tournaments/{tournament_tag}",
            model=models.TournamentDetail,
        )

    async def global_tournaments(
        self,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.TournamentSearchResult:
        """Fetch global tournaments.

        Calls ``GET /globaltournaments``.

        Args:
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of global tournaments.
        """

        params = _build_params(locals())
        return await self._get(
            "/globaltournaments",
            params=params,
            model=models.TournamentSearchResult,
        )

    async def cards_list(
        self,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.CardList:
        """Fetch the catalogue of Clash Royale cards.

        Calls ``GET /cards``.

        Args:
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of cards.
        """

        params = _build_params(locals())
        return await self._get(
            "/cards",
            params=params,
            model=models.CardList,
        )

    async def locations_list(
        self,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.LocationList:
        """Fetch all supported locations.

        Calls ``GET /locations``.

        Args:
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of locations.
        """

        params = _build_params(locals())
        return await self._get(
            "/locations",
            params=params,
            model=models.LocationList,
        )

    async def location_get(self, location_id: int) -> models.Location:
        """Fetch a single location.

        Calls ``GET /locations/{locationId}``.

        Args:
            location_id: Location identifier.

        Returns:
            The location details.
        """

        return await self._get(
            f"/locations/{location_id}",
            model=models.Location,
        )

    async def location_clan_rankings(
        self,
        location_id: int,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.ClanRankingList:
        """Fetch clan rankings for a location.

        Calls ``GET /locations/{locationId}/rankings/clans``.

        Args:
            location_id: Location identifier.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of ranked clans.
        """

        params = _build_params(locals(), exclude={"location_id"})
        return await self._get(
            f"/locations/{location_id}/rankings/clans",
            params=params,
            model=models.ClanRankingList,
        )

    async def location_player_rankings(
        self,
        location_id: int,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.PlayerRankingList:
        """Fetch player rankings for a location.

        Calls ``GET /locations/{locationId}/rankings/players``.

        Args:
            location_id: Location identifier.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of ranked players.
        """

        params = _build_params(locals(), exclude={"location_id"})
        return await self._get(
            f"/locations/{location_id}/rankings/players",
            params=params,
            model=models.PlayerRankingList,
        )

    async def location_clan_war_rankings(
        self,
        location_id: int,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.ClanWarsRankingList:
        """Fetch clan war rankings for a location.

        Calls ``GET /locations/{locationId}/rankings/clanwars``.

        Args:
            location_id: Location identifier.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of clans ranked by war performance.
        """

        params = _build_params(locals(), exclude={"location_id"})
        return await self._get(
            f"/locations/{location_id}/rankings/clanwars",
            params=params,
            model=models.ClanWarsRankingList,
        )


#: Backwards-compatible alias for the originally misspelled class name.
ClashRoyalClient = ClashRoyaleClient
