"""Tests for the Pydantic models and their camelCase aliases."""

from __future__ import annotations

import unittest

from supercellkit.models import ItemList, PagedList, SearchPaging, SupercellModel
from supercellkit.models import brawl_stars, clash_of_clans, clash_royale


class SharedModelTests(unittest.TestCase):
    def test_camel_case_alias_and_unknown_fields(self) -> None:
        class Sample(SupercellModel):
            best_trophies: int

        model = Sample.model_validate(
            {"bestTrophies": 10, "unknownField": "ignored"}
        )
        self.assertEqual(model.best_trophies, 10)
        self.assertEqual(
            model.model_dump(by_alias=True),
            {"bestTrophies": 10},
        )

    def test_paged_list_and_item_list(self) -> None:
        paged = PagedList[int].model_validate(
            {"items": [1, 2], "paging": {"cursors": {"after": "next"}}}
        )
        self.assertEqual(paged.items, [1, 2])
        self.assertEqual(paged.paging.cursors.after, "next")

        items = ItemList[int].model_validate({"items": [1, 2, 3]})
        self.assertEqual(items.items, [1, 2, 3])
        self.assertIsNone(items.paging)

    def test_search_paging_accepts_empty_cursors(self) -> None:
        paging = SearchPaging.model_validate({"cursors": {}})
        self.assertIsNone(paging.cursors.after)
        self.assertIsNone(paging.cursors.before)


class ClashRoyaleModelTests(unittest.TestCase):
    @staticmethod
    def player_payload() -> dict:
        return {
            "tag": "#2PP",
            "name": "Player",
            "expLevel": 10,
            "trophies": 5000,
            "bestTrophies": 6000,
            "arena": {"id": 1, "name": "Arena"},
            "wins": 100,
            "losses": 50,
            "battleCount": 150,
            "threeCrownWins": 10,
            "challengeCardsWon": 20,
            "challengeMaxWins": 12,
            "tournamentCardsWon": 0,
            "tournamentBattleCount": 0,
            "role": "member",
            "donations": 10,
            "donationsReceived": 20,
            "totalDonations": 1000,
            "warDayWins": 5,
            "clanCardsCollected": 50,
            "clan": {"tag": "#CLAN", "name": "Clan", "badgeId": 1},
            "leagueStatistics": {
                "currentSeason": {
                    "id": "2026-01",
                    "trophies": 5000,
                    "bestTrophies": 5100,
                }
            },
            "achievements": [],
            "badges": [],
            "cards": [],
            "currentFavouriteCard": {
                "name": "Knight",
                "id": 1,
                "level": 14,
                "count": 100,
                "maxLevel": 14,
                "iconUrls": {"medium": "https://example.test/knight.png"},
            },
            "starPoints": 10,
        }

    def test_player_detail(self) -> None:
        player = clash_royale.PlayerDetail.model_validate(
            self.player_payload()
        )
        self.assertEqual(player.exp_level, 10)
        self.assertEqual(player.current_favourite_card.name, "Knight")
        self.assertEqual(player.clan.badge_id, 1)
        self.assertEqual(
            player.model_dump(by_alias=True)["currentFavouriteCard"]["maxLevel"],
            14,
        )

    def test_clan_search_result_uses_light_item_model(self) -> None:
        result = clash_royale.ClanSearchResult.model_validate(
            {
                "items": [
                    {
                        "tag": "#CLAN",
                        "name": "Clan",
                        "type": "open",
                        "clanScore": 100,
                    }
                ],
                "paging": {"cursors": {"after": "next"}},
            }
        )
        self.assertIsInstance(result.items[0], clash_royale.ClanSearchItem)
        self.assertEqual(result.items[0].clan_score, 100)
        self.assertEqual(result.paging.cursors.after, "next")

    def test_war_and_river_race_models(self) -> None:
        current = clash_royale.WarCurrent.model_validate(
            {"state": "inWar", "warEndTime": "2026-01-01T00:00:00Z"}
        )
        self.assertEqual(current.state, "inWar")

        river_log = clash_royale.RiverRaceLog.model_validate(
            {
                "items": [
                    {
                        "seasonId": 1,
                        "createdDate": "2026-01-01T00:00:00Z",
                        "standings": [],
                    }
                ],
                "paging": {"cursors": {}},
            }
        )
        self.assertIsInstance(
            river_log.items[0],
            clash_royale.RiverRaceLogEntry,
        )

    def test_battle_log_entry(self) -> None:
        entry = clash_royale.BattleLogEntry.model_validate(
            {
                "type": "PvP",
                "battleTime": "20260101T000000.000Z",
                "isLadderTournament": False,
                "arena": {"id": 1, "name": "Arena"},
                "gameMode": {"id": 1, "name": "Ladder"},
                "deckSelection": "collection",
                "team": [
                    {
                        "tag": "#P",
                        "name": "P",
                        "startingTrophies": 100,
                        "trophyChange": 10,
                        "crowns": 3,
                        "clan": None,
                        "cards": [],
                    }
                ],
                "opponent": [],
            }
        )
        self.assertEqual(entry.team[0].crowns, 3)


class BrawlStarsModelTests(unittest.TestCase):
    def test_player_aliases_and_name_color(self) -> None:
        player = brawl_stars.Player.model_validate(
            {
                "tag": "#2PP",
                "name": "Player",
                "nameColor": [{"id": 1, "icon": "icon"}],
                "trophies": 100,
                "highestTrophies": 200,
                "highestPowerPlayPoints": 10,
                "expLevel": 5,
                "expPoints": 50,
                "isQualifiedFromChampionshipChallenge": False,
                "3vs3Victories": 30,
                "soloVictories": 10,
                "duoVictories": 5,
                "bestRoboRumbleTime": 1,
                "bestTimeAsBigBrawler": 2,
                "club": {"tag": "#CLUB", "name": "Club"},
                "brawlers": [],
            }
        )
        self.assertEqual(player.three_vs_three_victories, 30)
        self.assertIsInstance(player.name_color, list)
        self.assertEqual(player.club.tag, "#CLUB")

    def test_ranking_club_accepts_both_member_count_spellings(self) -> None:
        camel = brawl_stars.RankingClub.model_validate(
            {
                "tag": "#CLUB",
                "name": "Club",
                "trophies": 100,
                "rank": 1,
                "memberCount": 20,
            }
        )
        legacy = brawl_stars.RankingClub.model_validate(
            {
                "tag": "#CLUB",
                "name": "Club",
                "trophies": 100,
                "rank": 1,
                "membercount": 20,
            }
        )
        self.assertEqual(camel.member_count, 20)
        self.assertEqual(legacy.member_count, 20)

    def test_battle_log_accepts_object_and_list_forms(self) -> None:
        event = {"id": 1, "mode": "gemGrab", "map": "Map"}
        battle = {
            "mode": "gemGrab",
            "type": "ranked",
            "rank": 1,
            "trophyChange": 8,
            "players": [
                {
                    "tag": "#P",
                    "name": "P",
                    "brawler": {
                        "id": 1,
                        "name": "Shelly",
                        "power": 10,
                        "trophies": 500,
                    },
                }
            ],
        }

        object_form = brawl_stars.PlayerBattleLog.model_validate(
            {
                "items": [
                    {
                        "battleTime": "20260101T000000.000Z",
                        "event": event,
                        "battle": battle,
                    }
                ],
                "paging": {"cursors": {}},
            }
        )
        list_form = brawl_stars.PlayerBattleLog.model_validate(
            {
                "items": [
                    {
                        "battleTime": "20260101T000000.000Z",
                        "event": [event],
                        "battle": [battle],
                    }
                ],
                "paging": {"cursors": {}},
            }
        )

        self.assertIsInstance(object_form.items[0].battle, brawl_stars.Battle)
        self.assertIsInstance(list_form.items[0].battle, list)
        self.assertEqual(object_form.items[0].battle.players[0].brawler.name, "Shelly")

    def test_brawler_catalogue(self) -> None:
        catalogue = brawl_stars.BrawlerList.model_validate(
            {
                "items": [
                    {
                        "id": 1,
                        "name": "Shelly",
                        "power": 10,
                        "rank": 20,
                        "trophies": 500,
                        "highestTrophies": 600,
                        "starPowers": [{"id": 1, "name": "Star"}],
                        "gadgets": [{"id": 2, "name": "Gadget"}],
                    }
                ]
            }
        )
        self.assertEqual(catalogue.items[0].star_powers[0].name, "Star")
        self.assertEqual(catalogue.items[0].gadgets[0].name, "Gadget")


class ClashOfClansModelTests(unittest.TestCase):
    def test_player_minimal_payload(self) -> None:
        player = clash_of_clans.Player.model_validate(
            {
                "tag": "#2PP",
                "name": "Player",
                "expLevel": 10,
                "trophies": 1000,
                "bestTrophies": 1200,
                "donations": 10,
                "donationsReceived": 20,
            }
        )
        self.assertEqual(player.exp_level, 10)
        self.assertIsNone(player.clan)
        self.assertEqual(player.troops, [])

    def test_clan_minimal_payload(self) -> None:
        clan = clash_of_clans.Clan.model_validate(
            {"tag": "#CLAN", "name": "Clan", "type": "open"}
        )
        self.assertEqual(clan.tag, "#CLAN")
        self.assertEqual(clan.member_list, [])

    def test_war_and_league_group_models(self) -> None:
        war = clash_of_clans.CurrentWar.model_validate(
            {
                "state": "inWar",
                "teamSize": 15,
                "clan": {"tag": "#CLAN", "name": "Clan", "members": []},
                "opponent": {"tag": "#OTHER", "name": "Other", "members": []},
            }
        )
        self.assertEqual(war.team_size, 15)
        self.assertEqual(war.clan.name, "Clan")

        group = clash_of_clans.LeagueGroup.model_validate(
            {
                "state": "inWar",
                "season": "2026-01",
                "clans": [{"tag": "#CLAN", "name": "Clan", "members": []}],
                "rounds": [{"warTags": ["#WAR"]}],
            }
        )
        self.assertEqual(group.rounds[0].war_tags, ["#WAR"])

    def test_verify_token_and_rankings(self) -> None:
        response = clash_of_clans.VerifyTokenResponse.model_validate(
            {"tag": "#2PP", "token": "abc", "status": "ok"}
        )
        self.assertEqual(response.status, "ok")

        rankings = clash_of_clans.ClanRankingList.model_validate(
            {
                "items": [
                    {
                        "tag": "#CLAN",
                        "name": "Clan",
                        "rank": 1,
                        "previousRank": 2,
                        "clanPoints": 100,
                    }
                ],
                "paging": {"cursors": {}},
            }
        )
        self.assertEqual(rankings.items[0].previous_rank, 2)
        self.assertEqual(rankings.items[0].clan_points, 100)

    def test_capital_raid_and_battle_log_models(self) -> None:
        season = clash_of_clans.CapitalRaidSeason.model_validate(
            {
                "state": "ended",
                "capitalTotalLoot": 1000,
                "members": [{"tag": "#P"}],
            }
        )
        self.assertEqual(season.capital_total_loot, 1000)

        battle_log = clash_of_clans.BattleLog.model_validate(
            {
                "items": [
                    {
                        "battleType": "legend",
                        "attack": {"stars": 3, "destructionPercentage": 100},
                    }
                ],
                "paging": {"cursors": {}},
            }
        )
        self.assertEqual(battle_log.items[0].attack.stars, 3)


if __name__ == "__main__":
    unittest.main()
