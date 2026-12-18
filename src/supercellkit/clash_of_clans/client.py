"""Asynchronous client for the Clash of Clans API."""

from .._internal.http_async import _BaseSupercellClient
from .._internal.params import _PaginationParams, _build_params
from .._internal.tags import normalize_tag
from ..models import clash_of_clans as models

__all__ = ["ClashOfClansClient"]


class ClashOfClansClient(_BaseSupercellClient):
    """Asynchronous client for the official Clash of Clans API.

    The client must be used as an asynchronous context manager so the
    underlying :class:`aiohttp.ClientSession` is opened and closed correctly::

        async with ClashOfClansClient(token="...") as client:
            player = await client.player_get("#2PP")
    """

    BASE_URL = "https://api.clashofclans.com/v1"

    # --- Clans ---------------------------------------------------------

    async def clans_search(
        self,
        *,
        name: str | None = None,
        war_frequency: str | None = None,
        location_id: int | None = None,
        min_members: int | None = None,
        max_members: int | None = None,
        min_clan_points: int | None = None,
        min_clan_level: int | None = None,
        label_ids: list[int] | None = None,
        pagination: _PaginationParams | None = None,
    ) -> models.ClanSearchResult:
        """Search clans by name, war frequency, location, size, points or level.

        Calls ``GET /clans``.

        Args:
            name: Clan name fragment to search for.
            war_frequency: War frequency filter.
            location_id: Restrict results to a location identifier.
            min_members: Minimum number of clan members.
            max_members: Maximum number of clan members.
            min_clan_points: Minimum clan points.
            min_clan_level: Minimum clan level.
            label_ids: Label identifiers the clan must have.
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
            A paginated list of clan war entries.
        """

        clan_tag = normalize_tag(clan_tag)
        params = _build_params(locals(), exclude={"clan_tag"})
        return await self._get(
            f"/clans/{clan_tag}/warlog",
            params=params,
            model=models.WarLog,
        )

    async def clan_current_war(self, clan_tag: str) -> models.CurrentWar:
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
            model=models.CurrentWar,
        )

    async def clan_current_war_league_group(
        self,
        clan_tag: str,
    ) -> models.LeagueGroup:
        """Fetch the current war league group of a clan.

        Calls ``GET /clans/{clanTag}/currentwar/leaguegroup``.

        Args:
            clan_tag: Clan tag, with or without the leading ``#``.

        Returns:
            The current war league group.
        """

        clan_tag = normalize_tag(clan_tag)
        return await self._get(
            f"/clans/{clan_tag}/currentwar/leaguegroup",
            model=models.LeagueGroup,
        )

    async def clan_capital_raid_seasons(
        self,
        clan_tag: str,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.CapitalRaidSeasonList:
        """Fetch the capital raid seasons of a clan.

        Calls ``GET /clans/{clanTag}/capitalraidseasons``.

        Args:
            clan_tag: Clan tag, with or without the leading ``#``.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of capital raid seasons.
        """

        clan_tag = normalize_tag(clan_tag)
        params = _build_params(locals(), exclude={"clan_tag"})
        return await self._get(
            f"/clans/{clan_tag}/capitalraidseasons",
            params=params,
            model=models.CapitalRaidSeasonList,
        )

    # --- War leagues ---------------------------------------------------

    async def war_league_war_get(self, war_tag: str) -> models.WarLeagueWar:
        """Fetch a clan war league war.

        Calls ``GET /clanwarleagues/wars/{warTag}``.

        Args:
            war_tag: War tag, with or without the leading ``#``.

        Returns:
            The war details.
        """

        war_tag = normalize_tag(war_tag)
        return await self._get(
            f"/clanwarleagues/wars/{war_tag}",
            model=models.WarLeagueWar,
        )

    # --- Players -------------------------------------------------------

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
    ) -> models.BattleLog:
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
            model=models.BattleLog,
        )

    async def player_league_history(
        self,
        player_tag: str,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.LeagueHistory:
        """Fetch a player's legend league history.

        Calls ``GET /players/{playerTag}/leaguehistory``.

        Args:
            player_tag: Player tag, with or without the leading ``#``.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of league history seasons.
        """

        player_tag = normalize_tag(player_tag)
        params = _build_params(locals(), exclude={"player_tag"})
        return await self._get(
            f"/players/{player_tag}/leaguehistory",
            params=params,
            model=models.LeagueHistory,
        )

    async def player_verify_token(
        self,
        player_tag: str,
        token: str,
    ) -> models.VerifyTokenResponse:
        """Verify a player's account ownership token.

        Calls ``POST /players/{playerTag}/verifytoken`` with a JSON body
        containing ``{"token": token}``.

        Args:
            player_tag: Player tag, with or without the leading ``#``.
            token: In-game API token to verify.

        Returns:
            The verification response.
        """

        player_tag = normalize_tag(player_tag)
        return await self._post(
            f"/players/{player_tag}/verifytoken",
            json={"token": token},
            model=models.VerifyTokenResponse,
        )

    # --- Leagues -------------------------------------------------------

    async def leagues_list(
        self,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.LeagueList:
        """Fetch all leagues.

        Calls ``GET /leagues``.

        Args:
            pagination: Optional pagination parameters.

        Returns:
            The list of leagues.
        """

        params = _build_params(locals())
        return await self._get(
            "/leagues",
            params=params,
            model=models.LeagueList,
        )

    async def league_get(self, league_id: int) -> models.League:
        """Fetch a single league.

        Calls ``GET /leagues/{leagueId}``.

        Args:
            league_id: League identifier.

        Returns:
            The league details.
        """

        return await self._get(
            f"/leagues/{league_id}",
            model=models.League,
        )

    async def league_seasons(
        self,
        league_id: int,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.LeagueSeasonList:
        """Fetch the seasons of a league.

        Calls ``GET /leagues/{leagueId}/seasons``.

        Args:
            league_id: League identifier.
            pagination: Optional pagination parameters.

        Returns:
            The list of league seasons.
        """

        params = _build_params(locals(), exclude={"league_id"})
        return await self._get(
            f"/leagues/{league_id}/seasons",
            params=params,
            model=models.LeagueSeasonList,
        )

    async def league_season_rankings(
        self,
        league_id: int,
        season_id: str,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.LeagueSeasonRankingList:
        """Fetch player rankings for a league season.

        Calls ``GET /leagues/{leagueId}/seasons/{seasonId}``.

        Args:
            league_id: League identifier.
            season_id: Season identifier.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of ranked players.
        """

        params = _build_params(
            locals(),
            exclude={"league_id", "season_id"},
        )
        return await self._get(
            f"/leagues/{league_id}/seasons/{season_id}",
            params=params,
            model=models.LeagueSeasonRankingList,
        )

    async def league_tiers_list(
        self,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.LeagueTierList:
        """Fetch all league tiers.

        Calls ``GET /leaguetiers``.

        Args:
            pagination: Optional pagination parameters.

        Returns:
            The list of league tiers.
        """

        params = _build_params(locals())
        return await self._get(
            "/leaguetiers",
            params=params,
            model=models.LeagueTierList,
        )

    async def league_tier_get(self, league_tier_id: int) -> models.LeagueTier:
        """Fetch a single league tier.

        Calls ``GET /leaguetiers/{leagueTierId}``.

        Args:
            league_tier_id: League tier identifier.

        Returns:
            The league tier details.
        """

        return await self._get(
            f"/leaguetiers/{league_tier_id}",
            model=models.LeagueTier,
        )

    async def capital_leagues_list(
        self,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.CapitalLeagueList:
        """Fetch all clan capital leagues.

        Calls ``GET /capitalleagues``.

        Args:
            pagination: Optional pagination parameters.

        Returns:
            The list of clan capital leagues.
        """

        params = _build_params(locals())
        return await self._get(
            "/capitalleagues",
            params=params,
            model=models.CapitalLeagueList,
        )

    async def capital_league_get(
        self,
        league_id: int,
    ) -> models.CapitalLeague:
        """Fetch a single clan capital league.

        Calls ``GET /capitalleagues/{leagueId}``.

        Args:
            league_id: League identifier.

        Returns:
            The clan capital league details.
        """

        return await self._get(
            f"/capitalleagues/{league_id}",
            model=models.CapitalLeague,
        )

    async def builder_base_leagues_list(
        self,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.BuilderBaseLeagueList:
        """Fetch all builder base leagues.

        Calls ``GET /builderbaseleagues``.

        Args:
            pagination: Optional pagination parameters.

        Returns:
            The list of builder base leagues.
        """

        params = _build_params(locals())
        return await self._get(
            "/builderbaseleagues",
            params=params,
            model=models.BuilderBaseLeagueList,
        )

    async def builder_base_league_get(
        self,
        league_id: int,
    ) -> models.BuilderBaseLeague:
        """Fetch a single builder base league.

        Calls ``GET /builderbaseleagues/{leagueId}``.

        Args:
            league_id: League identifier.

        Returns:
            The builder base league details.
        """

        return await self._get(
            f"/builderbaseleagues/{league_id}",
            model=models.BuilderBaseLeague,
        )

    async def war_leagues_list(
        self,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.WarLeagueList:
        """Fetch all clan war leagues.

        Calls ``GET /warleagues``.

        Args:
            pagination: Optional pagination parameters.

        Returns:
            The list of clan war leagues.
        """

        params = _build_params(locals())
        return await self._get(
            "/warleagues",
            params=params,
            model=models.WarLeagueList,
        )

    async def war_league_get(self, league_id: int) -> models.WarLeague:
        """Fetch a single clan war league.

        Calls ``GET /warleagues/{leagueId}``.

        Args:
            league_id: League identifier.

        Returns:
            The clan war league details.
        """

        return await self._get(
            f"/warleagues/{league_id}",
            model=models.WarLeague,
        )

    async def league_group_get(
        self,
        league_group_tag: str,
        league_season_id: str,
    ) -> models.LeagueGroup:
        """Fetch a war league group by tag and season.

        Calls ``GET /leaguegroup/{leagueGroupTag}/{leagueSeasonId}``.

        Args:
            league_group_tag: League group tag.
            league_season_id: League season identifier.

        Returns:
            The war league group.
        """

        league_group_tag = normalize_tag(league_group_tag)
        return await self._get(
            f"/leaguegroup/{league_group_tag}/{league_season_id}",
            model=models.LeagueGroup,
        )

    # --- Locations -----------------------------------------------------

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
            The list of locations.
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

    async def location_builder_base_clan_rankings(
        self,
        location_id: int,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.BuilderBaseClanRankingList:
        """Fetch builder base clan rankings for a location.

        Calls ``GET /locations/{locationId}/rankings/clans-builder-base``.

        Args:
            location_id: Location identifier.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of ranked builder base clans.
        """

        params = _build_params(locals(), exclude={"location_id"})
        return await self._get(
            f"/locations/{location_id}/rankings/clans-builder-base",
            params=params,
            model=models.BuilderBaseClanRankingList,
        )

    async def location_builder_base_player_rankings(
        self,
        location_id: int,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.BuilderBasePlayerRankingList:
        """Fetch builder base player rankings for a location.

        Calls ``GET /locations/{locationId}/rankings/players-builder-base``.

        Args:
            location_id: Location identifier.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of ranked builder base players.
        """

        params = _build_params(locals(), exclude={"location_id"})
        return await self._get(
            f"/locations/{location_id}/rankings/players-builder-base",
            params=params,
            model=models.BuilderBasePlayerRankingList,
        )

    async def location_capital_rankings(
        self,
        location_id: int,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.CapitalClanRankingList:
        """Fetch clan capital rankings for a location.

        Calls ``GET /locations/{locationId}/rankings/capitals``.

        Args:
            location_id: Location identifier.
            pagination: Optional pagination parameters.

        Returns:
            A paginated list of ranked clan capital clans.
        """

        params = _build_params(locals(), exclude={"location_id"})
        return await self._get(
            f"/locations/{location_id}/rankings/capitals",
            params=params,
            model=models.CapitalClanRankingList,
        )

    # --- Gold pass and labels -----------------------------------------

    async def gold_pass_current_season(self) -> models.GoldPassSeason:
        """Fetch the current gold pass season.

        Calls ``GET /goldpass/seasons/current``.

        Returns:
            The current gold pass season.
        """

        return await self._get(
            "/goldpass/seasons/current",
            model=models.GoldPassSeason,
        )

    async def player_labels(
        self,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.LabelList:
        """Fetch the catalogue of player labels.

        Calls ``GET /labels/players``.

        Args:
            pagination: Optional pagination parameters.

        Returns:
            The list of player labels.
        """

        params = _build_params(locals())
        return await self._get(
            "/labels/players",
            params=params,
            model=models.LabelList,
        )

    async def clan_labels(
        self,
        *,
        pagination: _PaginationParams | None = None,
    ) -> models.LabelList:
        """Fetch the catalogue of clan labels.

        Calls ``GET /labels/clans``.

        Args:
            pagination: Optional pagination parameters.

        Returns:
            The list of clan labels.
        """

        params = _build_params(locals())
        return await self._get(
            "/labels/clans",
            params=params,
            model=models.LabelList,
        )


#: Backwards-compatible alias for the originally misspelled class name.
ClashofClansClient = ClashOfClansClient
