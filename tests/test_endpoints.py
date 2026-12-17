"""Endpoint mapping tests: every public method must call the right path.

The HTTP transport is replaced with an ``AsyncMock`` so these tests are fast,
deterministic and do not need an API token or network access.
"""

from __future__ import annotations

import unittest
from unittest.mock import AsyncMock

from supercellkit import (
    BrawlStarsClient,
    ClashOfClansClient,
    ClashRoyaleClient,
    PaginationParams,
)
from supercellkit.clash_royale import client as clash_royale_client
from supercellkit.models import brawl_stars as bs
from supercellkit.models import clash_of_clans as coc
from supercellkit.models import clash_royale as cr

NO_PARAMS = object()
SENTINEL = object()


class EndpointTestCase(unittest.IsolatedAsyncioTestCase):
    async def _check_get(
        self,
        client,
        method_name: str,
        *,
        args: tuple = (),
        kwargs: dict | None = None,
        path: str,
        model,
        params=NO_PARAMS,
    ) -> None:
        client._get = AsyncMock(return_value=SENTINEL)  # type: ignore[method-assign]
        result = await getattr(client, method_name)(*args, **(kwargs or {}))
        self.assertIs(result, SENTINEL)

        expected_kwargs = {"model": model}
        if params is not NO_PARAMS:
            expected_kwargs["params"] = params
        client._get.assert_awaited_once_with(path, **expected_kwargs)

    async def _check_post(
        self,
        client,
        method_name: str,
        *,
        args: tuple = (),
        kwargs: dict | None = None,
        path: str,
        model,
        json,
    ) -> None:
        client._post = AsyncMock(return_value=SENTINEL)  # type: ignore[method-assign]
        result = await getattr(client, method_name)(*args, **(kwargs or {}))
        self.assertIs(result, SENTINEL)
        client._post.assert_awaited_once_with(
            path,
            json=json,
            model=model,
        )


class ClashRoyaleEndpointTests(EndpointTestCase):
    def client(self) -> ClashRoyaleClient:
        return ClashRoyaleClient(token="token")

    async def test_clans_list(self) -> None:
        await self._check_get(
            self.client(),
            "clans_list",
            path="/clans",
            params={},
            model=cr.ClanSearchResult,
        )
        await self._check_get(
            self.client(),
            "clans_list",
            kwargs={
                "name": "Clan",
                "location_id": 1,
                "min_members": 2,
                "max_members": 3,
                "min_score": 4,
                "max_score": 5,
                "pagination": PaginationParams(limit=6, after="cursor"),
            },
            path="/clans",
            params={
                "name": "Clan",
                "locationId": 1,
                "minMembers": 2,
                "maxMembers": 3,
                "minScore": 4,
                "maxScore": 5,
                "limit": 6,
                "after": "cursor",
            },
            model=cr.ClanSearchResult,
        )

    async def test_clan_endpoints(self) -> None:
        cases = [
            ("clan_get", "#abc", "/clans/%23ABC", NO_PARAMS, cr.Clan),
            (
                "clan_members",
                "#abc",
                "/clans/%23ABC/members",
                {},
                cr.ClanMemberList,
            ),
            (
                "clan_war_log",
                "#abc",
                "/clans/%23ABC/warlog",
                {},
                cr.WarLog,
            ),
            (
                "clan_current_war",
                "#abc",
                "/clans/%23ABC/currentwar",
                NO_PARAMS,
                cr.WarCurrent,
            ),
            (
                "clan_current_river_race",
                "#abc",
                "/clans/%23ABC/currentriverrace",
                NO_PARAMS,
                cr.RiverRace,
            ),
            (
                "clan_river_race_log",
                "#abc",
                "/clans/%23ABC/riverracelog",
                {},
                cr.RiverRaceLog,
            ),
        ]
        for name, tag, path, params, model in cases:
            with self.subTest(name=name):
                await self._check_get(
                    self.client(),
                    name,
                    args=(tag,),
                    path=path,
                    params=params,
                    model=model,
                )

    async def test_clan_pagination(self) -> None:
        cases = [
            ("clan_members", cr.ClanMemberList),
            ("clan_war_log", cr.WarLog),
            ("clan_river_race_log", cr.RiverRaceLog),
        ]
        for name, model in cases:
            with self.subTest(name=name):
                await self._check_get(
                    self.client(),
                    name,
                    args=("#abc",),
                    kwargs={"pagination": PaginationParams(limit=2, after="a")},
                    path=f"/clans/%23ABC/{name.removeprefix('clan_').replace('_', '')}",
                    params={"limit": 2, "after": "a"},
                    model=model,
                )

    async def test_player_endpoints(self) -> None:
        cases = [
            (
                "player_get",
                ("#abc",),
                "/players/%23ABC",
                NO_PARAMS,
                cr.PlayerDetail,
            ),
            (
                "player_upcoming_chests",
                ("#abc",),
                "/players/%23ABC/upcomingchests",
                NO_PARAMS,
                cr.ChestList,
            ),
            (
                "player_battle_log",
                ("#abc",),
                "/players/%23ABC/battlelog",
                NO_PARAMS,
                clash_royale_client._BATTLE_LOG_ADAPTER,
            ),
        ]
        for name, args, path, params, model in cases:
            with self.subTest(name=name):
                await self._check_get(
                    self.client(),
                    name,
                    args=args,
                    path=path,
                    params=params,
                    model=model,
                )

    async def test_tournament_and_catalogue_endpoints(self) -> None:
        cases = [
            (
                "tournaments_list",
                (),
                {},
                "/tournaments",
                {},
                cr.TournamentSearchResult,
            ),
            (
                "tournament_get",
                ("#abc",),
                {},
                "/tournaments/%23ABC",
                NO_PARAMS,
                cr.TournamentDetail,
            ),
            (
                "global_tournaments",
                (),
                {},
                "/globaltournaments",
                {},
                cr.TournamentSearchResult,
            ),
            (
                "cards_list",
                (),
                {},
                "/cards",
                {},
                cr.CardList,
            ),
            (
                "locations_list",
                (),
                {},
                "/locations",
                {},
                cr.LocationList,
            ),
            (
                "location_get",
                (42,),
                {},
                "/locations/42",
                NO_PARAMS,
                cr.Location,
            ),
        ]
        for name, args, kwargs, path, params, model in cases:
            with self.subTest(name=name):
                await self._check_get(
                    self.client(),
                    name,
                    args=args,
                    kwargs=kwargs,
                    path=path,
                    params=params,
                    model=model,
                )

        await self._check_get(
            self.client(),
            "tournaments_list",
            kwargs={
                "name": "Cup",
                "pagination": PaginationParams(limit=1),
            },
            path="/tournaments",
            params={"name": "Cup", "limit": 1},
            model=cr.TournamentSearchResult,
        )

    async def test_location_rankings(self) -> None:
        cases = [
            ("location_clan_rankings", cr.ClanRankingList, "clans"),
            ("location_player_rankings", cr.PlayerRankingList, "players"),
            (
                "location_clan_war_rankings",
                cr.ClanWarsRankingList,
                "clanwars",
            ),
        ]
        for name, model, suffix in cases:
            with self.subTest(name=name):
                await self._check_get(
                    self.client(),
                    name,
                    args=(42,),
                    path=f"/locations/42/rankings/{suffix}",
                    params={},
                    model=model,
                )
                await self._check_get(
                    self.client(),
                    name,
                    args=(42,),
                    kwargs={
                        "pagination": PaginationParams(
                            limit=3,
                            before="cursor",
                        )
                    },
                    path=f"/locations/42/rankings/{suffix}",
                    params={"limit": 3, "before": "cursor"},
                    model=model,
                )


class BrawlStarsEndpointTests(EndpointTestCase):
    def client(self) -> BrawlStarsClient:
        return BrawlStarsClient(token="token")

    async def test_player_and_club_endpoints(self) -> None:
        cases = [
            (
                "player_get",
                ("#abc",),
                "/players/%23ABC",
                NO_PARAMS,
                bs.Player,
            ),
            (
                "player_battle_log",
                ("#abc",),
                "/players/%23ABC/battlelog",
                {},
                bs.PlayerBattleLog,
            ),
            (
                "club_get",
                ("#abc",),
                "/clubs/%23ABC",
                NO_PARAMS,
                bs.Club,
            ),
            (
                "club_members",
                ("#abc",),
                "/clubs/%23ABC/members",
                {},
                bs.ClubMemberList,
            ),
            (
                "brawlers_list",
                (),
                "/brawlers",
                NO_PARAMS,
                bs.BrawlerList,
            ),
        ]
        for name, args, path, params, model in cases:
            with self.subTest(name=name):
                await self._check_get(
                    self.client(),
                    name,
                    args=args,
                    path=path,
                    params=params,
                    model=model,
                )

    async def test_paginated_club_and_battle_log(self) -> None:
        await self._check_get(
            self.client(),
            "player_battle_log",
            args=("#abc",),
            kwargs={"pagination": PaginationParams(limit=2, after="a")},
            path="/players/%23ABC/battlelog",
            params={"limit": 2, "after": "a"},
            model=bs.PlayerBattleLog,
        )
        await self._check_get(
            self.client(),
            "club_members",
            args=("#abc",),
            kwargs={"pagination": PaginationParams(before="b")},
            path="/clubs/%23ABC/members",
            params={"before": "b"},
            model=bs.ClubMemberList,
        )

    async def test_country_rankings(self) -> None:
        cases = [
            (
                "country_player_rankings",
                ("RU",),
                "/rankings/RU/players",
                bs.RankingPlayerList,
            ),
            (
                "country_club_rankings",
                ("RU",),
                "/rankings/RU/clubs",
                bs.RankingClubList,
            ),
            (
                "country_brawler_rankings",
                ("RU", 16000000),
                "/rankings/RU/brawlers/16000000",
                bs.RankingBrawlerList,
            ),
        ]
        for name, args, path, model in cases:
            with self.subTest(name=name):
                await self._check_get(
                    self.client(),
                    name,
                    args=args,
                    path=path,
                    params={},
                    model=model,
                )
                await self._check_get(
                    self.client(),
                    name,
                    args=args,
                    kwargs={"pagination": PaginationParams(limit=5)},
                    path=path,
                    params={"limit": 5},
                    model=model,
                )


class ClashOfClansEndpointTests(EndpointTestCase):
    def client(self) -> ClashOfClansClient:
        return ClashOfClansClient(token="token")

    async def test_clan_endpoints(self) -> None:
        cases = [
            (
                "clan_get",
                ("#abc",),
                "/clans/%23ABC",
                NO_PARAMS,
                coc.Clan,
            ),
            (
                "clan_members",
                ("#abc",),
                "/clans/%23ABC/members",
                {},
                coc.ClanMemberList,
            ),
            (
                "clan_war_log",
                ("#abc",),
                "/clans/%23ABC/warlog",
                {},
                coc.WarLog,
            ),
            (
                "clan_current_war",
                ("#abc",),
                "/clans/%23ABC/currentwar",
                NO_PARAMS,
                coc.CurrentWar,
            ),
            (
                "clan_current_war_league_group",
                ("#abc",),
                "/clans/%23ABC/currentwar/leaguegroup",
                NO_PARAMS,
                coc.LeagueGroup,
            ),
            (
                "clan_capital_raid_seasons",
                ("#abc",),
                "/clans/%23ABC/capitalraidseasons",
                {},
                coc.CapitalRaidSeasonList,
            ),
            (
                "war_league_war_get",
                ("#abc",),
                "/clanwarleagues/wars/%23ABC",
                NO_PARAMS,
                coc.WarLeagueWar,
            ),
        ]
        for name, args, path, params, model in cases:
            with self.subTest(name=name):
                await self._check_get(
                    self.client(),
                    name,
                    args=args,
                    path=path,
                    params=params,
                    model=model,
                )

    async def test_clan_search_and_pagination(self) -> None:
        await self._check_get(
            self.client(),
            "clans_search",
            kwargs={
                "name": "Clan",
                "war_frequency": "always",
                "location_id": 1,
                "min_members": 2,
                "max_members": 3,
                "min_clan_points": 4,
                "min_clan_level": 5,
                "label_ids": [6, 7],
                "pagination": PaginationParams(limit=8, after="a"),
            },
            path="/clans",
            params={
                "name": "Clan",
                "warFrequency": "always",
                "locationId": 1,
                "minMembers": 2,
                "maxMembers": 3,
                "minClanPoints": 4,
                "minClanLevel": 5,
                "labelIds": [6, 7],
                "limit": 8,
                "after": "a",
            },
            model=coc.ClanSearchResult,
        )
        await self._check_get(
            self.client(),
            "clan_members",
            args=("#abc",),
            kwargs={"pagination": PaginationParams(before="b")},
            path="/clans/%23ABC/members",
            params={"before": "b"},
            model=coc.ClanMemberList,
        )

    async def test_player_endpoints(self) -> None:
        cases = [
            (
                "player_get",
                ("#abc",),
                "/players/%23ABC",
                NO_PARAMS,
                coc.Player,
            ),
            (
                "player_battle_log",
                ("#abc",),
                "/players/%23ABC/battlelog",
                {},
                coc.BattleLog,
            ),
            (
                "player_league_history",
                ("#abc",),
                "/players/%23ABC/leaguehistory",
                {},
                coc.LeagueHistory,
            ),
        ]
        for name, args, path, params, model in cases:
            with self.subTest(name=name):
                await self._check_get(
                    self.client(),
                    name,
                    args=args,
                    path=path,
                    params=params,
                    model=model,
                )

        await self._check_post(
            self.client(),
            "player_verify_token",
            args=("#abc", "token-value"),
            path="/players/%23ABC/verifytoken",
            json={"token": "token-value"},
            model=coc.VerifyTokenResponse,
        )

    async def test_league_endpoints(self) -> None:
        cases = [
            ("leagues_list", (), "/leagues", {}, coc.LeagueList),
            ("league_get", (1,), "/leagues/1", NO_PARAMS, coc.League),
            (
                "league_seasons",
                (1,),
                "/leagues/1/seasons",
                {},
                coc.LeagueSeasonList,
            ),
            (
                "league_season_rankings",
                (1, "2026-01"),
                "/leagues/1/seasons/2026-01",
                {},
                coc.LeagueSeasonRankingList,
            ),
            (
                "league_tiers_list",
                (),
                "/leaguetiers",
                {},
                coc.LeagueTierList,
            ),
            (
                "league_tier_get",
                (2,),
                "/leaguetiers/2",
                NO_PARAMS,
                coc.LeagueTier,
            ),
            (
                "capital_leagues_list",
                (),
                "/capitalleagues",
                {},
                coc.CapitalLeagueList,
            ),
            (
                "capital_league_get",
                (3,),
                "/capitalleagues/3",
                NO_PARAMS,
                coc.CapitalLeague,
            ),
            (
                "builder_base_leagues_list",
                (),
                "/builderbaseleagues",
                {},
                coc.BuilderBaseLeagueList,
            ),
            (
                "builder_base_league_get",
                (4,),
                "/builderbaseleagues/4",
                NO_PARAMS,
                coc.BuilderBaseLeague,
            ),
            (
                "war_leagues_list",
                (),
                "/warleagues",
                {},
                coc.WarLeagueList,
            ),
            (
                "war_league_get",
                (5,),
                "/warleagues/5",
                NO_PARAMS,
                coc.WarLeague,
            ),
            (
                "league_group_get",
                ("#abc", "2026-01"),
                "/leaguegroup/%23ABC/2026-01",
                NO_PARAMS,
                coc.LeagueGroup,
            ),
        ]
        for name, args, path, params, model in cases:
            with self.subTest(name=name):
                await self._check_get(
                    self.client(),
                    name,
                    args=args,
                    path=path,
                    params=params,
                    model=model,
                )

    async def test_location_endpoints(self) -> None:
        cases = [
            ("locations_list", (), "/locations", {}, coc.LocationList),
            ("location_get", (6,), "/locations/6", NO_PARAMS, coc.Location),
            (
                "location_clan_rankings",
                (6,),
                "/locations/6/rankings/clans",
                {},
                coc.ClanRankingList,
            ),
            (
                "location_player_rankings",
                (6,),
                "/locations/6/rankings/players",
                {},
                coc.PlayerRankingList,
            ),
            (
                "location_builder_base_clan_rankings",
                (6,),
                "/locations/6/rankings/clans-builder-base",
                {},
                coc.BuilderBaseClanRankingList,
            ),
            (
                "location_builder_base_player_rankings",
                (6,),
                "/locations/6/rankings/players-builder-base",
                {},
                coc.BuilderBasePlayerRankingList,
            ),
            (
                "location_capital_rankings",
                (6,),
                "/locations/6/rankings/capitals",
                {},
                coc.CapitalClanRankingList,
            ),
        ]
        for name, args, path, params, model in cases:
            with self.subTest(name=name):
                await self._check_get(
                    self.client(),
                    name,
                    args=args,
                    path=path,
                    params=params,
                    model=model,
                )

    async def test_ranking_pagination(self) -> None:
        cases = [
            ("location_clan_rankings", coc.ClanRankingList),
            ("location_player_rankings", coc.PlayerRankingList),
            (
                "location_builder_base_clan_rankings",
                coc.BuilderBaseClanRankingList,
            ),
            (
                "location_builder_base_player_rankings",
                coc.BuilderBasePlayerRankingList,
            ),
            ("location_capital_rankings", coc.CapitalClanRankingList),
        ]
        for name, model in cases:
            with self.subTest(name=name):
                await self._check_get(
                    self.client(),
                    name,
                    args=(6,),
                    kwargs={"pagination": PaginationParams(limit=2, after="a")},
                    path={
                        "location_clan_rankings": "/locations/6/rankings/clans",
                        "location_player_rankings": "/locations/6/rankings/players",
                        "location_builder_base_clan_rankings": (
                            "/locations/6/rankings/clans-builder-base"
                        ),
                        "location_builder_base_player_rankings": (
                            "/locations/6/rankings/players-builder-base"
                        ),
                        "location_capital_rankings": "/locations/6/rankings/capitals",
                    }[name],
                    params={"limit": 2, "after": "a"},
                    model=model,
                )

    async def test_gold_pass_and_labels(self) -> None:
        await self._check_get(
            self.client(),
            "gold_pass_current_season",
            path="/goldpass/seasons/current",
            model=coc.GoldPassSeason,
        )
        for name, path in (
            ("player_labels", "/labels/players"),
            ("clan_labels", "/labels/clans"),
        ):
            with self.subTest(name=name):
                await self._check_get(
                    self.client(),
                    name,
                    path=path,
                    params={},
                    model=coc.LabelList,
                )
                await self._check_get(
                    self.client(),
                    name,
                    kwargs={"pagination": PaginationParams(limit=1)},
                    path=path,
                    params={"limit": 1},
                    model=coc.LabelList,
                )


if __name__ == "__main__":
    unittest.main()
