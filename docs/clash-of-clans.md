# Clash of Clans API

- **Async client:** `from supercellkit import ClashOfClansClient` (alias
  `ClashofClansClient`)
- **Sync client:** `from supercellkit.sync import ClashOfClansClient` (alias
  `ClashofClansClient`)
- **Base URL:** `https://api.clashofclans.com/v1`

There are 34 `GET` endpoints and one `POST` endpoint
(`player_verify_token`). Endpoints that can return multiple pages accept an
optional `pagination: PaginationParams` argument and return `PagedList[T]`
(`items` + `paging.cursors`). Catalogue endpoints return `ItemList[T]`
(`items`, with an optional `paging`).

```python
from supercellkit import ClashOfClansClient, PaginationParams

async with ClashOfClansClient(token="YOUR_TOKEN") as client:
    player = await client.player_get("#2PP")
    print(player.name, player.exp_level, player.clan)

    members = await client.clan_members(
        "#2PP",
        pagination=PaginationParams(limit=20),
    )
    print([member.name for member in members.items])
```

Synchronous usage:

```python
from supercellkit.sync import ClashOfClansClient

with ClashOfClansClient(token="YOUR_TOKEN") as client:
    player = client.player_get("#2PP")
```

## Clans

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `clans_search(...)` | GET | `/clans` | `ClanSearchResult` — `PagedList[Clan]` |
| `clan_get(clan_tag)` | GET | `/clans/{clanTag}` | `Clan` |
| `clan_members(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/members` | `ClanMemberList` — `PagedList[ClanMember]` |
| `clan_war_log(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/warlog` | `WarLog` — `PagedList[WarLogEntry]` |
| `clan_current_war(clan_tag)` | GET | `/clans/{clanTag}/currentwar` | `CurrentWar` |
| `clan_current_war_league_group(clan_tag)` | GET | `/clans/{clanTag}/currentwar/leaguegroup` | `LeagueGroup` |
| `clan_capital_raid_seasons(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/capitalraidseasons` | `CapitalRaidSeasonList` — `PagedList[CapitalRaidSeason]` |

`clans_search` query arguments (all optional, `snake_case` is converted to
`camelCase`): `name`, `war_frequency` → `warFrequency`, `location_id` →
`locationId`, `min_members` → `minMembers`, `max_members` → `maxMembers`,
`min_clan_points` → `minClanPoints`, `min_clan_level` → `minClanLevel`,
`label_ids` → `labelIds` and `pagination`.

### Returned data

- **`Clan`** — full clan profile: `tag`, `name`, `type`, `description`,
  `location` (`Location`), `chat_language` (`Language`), `members` (count),
  `member_list` (`list[ClanMember]`), `clan_level`, `clan_points`,
  `clan_builder_base_points`, `clan_capital_points`, `required_trophies`,
  `required_builder_base_trophies`, `required_townhall_level`,
  `war_frequency`, `war_win_streak`, `war_wins`, `war_ties`, `war_losses`,
  `is_war_log_public`, `is_family_friendly`, `war_league` (`WarLeague`),
  `capital_league` (`CapitalLeague`), `clan_capital` (`ClanCapital` with
  `capital_hall_level` and `districts`), `labels` (`list[Label]`) and
  `badge_urls` (`IconUrls`).
- **`ClanMember`** — `tag`, `name`, `role`, `town_hall_level`, `exp_level`,
  `league` (`League`), `league_tier` (`LeagueTier`), `builder_base_league`
  (`BuilderBaseLeague`), `clan_rank`, `previous_clan_rank`, `donations`,
  `donations_received`, `trophies`, `builder_base_trophies`, `player_house`
  (`PlayerHouse`).
- **`WarLogEntry`** — historical war: `result` (`win`/`lose`/`tie`),
  `end_time`, `team_size`, `attacks_per_member`, `type`, `opponent` and `clan`
  (`WarLogClan` with `tag`, `name`, `badge_urls`, `clan_level`, `attacks`,
  `stars`, `destruction_percentage`, `exp_earned`).
- **`CurrentWar`** — current war state: `state`, `team_size`,
  `attacks_per_member`, `preparation_start_time`, `start_time`, `end_time`,
  `clan` and `opponent` (`WarClan`), plus `war_type` and `tag` when returned
  by the war league endpoint. `WarClan` contains `tag`, `name`, `badge_urls`,
  `clan_level`, `attacks`, `stars`, `destruction_percentage` and `members`
  (`list[WarMember]`; each has `tag`, `name`, `town_hall_level`,
  `map_position`, `opponent_attacks`, `best_opponent_attack` and `attacks`
  as `list[WarAttack]`).
- **`LeagueGroup`** — war league group: `state`, `season`, `clans`
  (`list[LeagueGroupClan]`) and `rounds` (`list[LeagueGroupRound]`, each with
  `war_tags: list[str]`). `LeagueGroupClan` has `tag`, `name`, `clan_level`,
  `badge_urls` and `members` (`list[LeagueGroupMember]` with `tag`, `name`,
  `town_hall_level`).
- **`CapitalRaidSeason`** — raid weekend entry: `state`, `start_time`,
  `end_time`, `capital_total_loot`, `raids_completed`,
  `offensive_reward_claimed`, `defensive_reward_claimed`, `clan`, `attack_log`,
  `defense_log`, `members`, `districts`. Nested raid logs, members and
  districts are returned as decoded dictionaries because their shapes are not
  fully documented.

## War leagues

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `war_league_war_get(war_tag)` | GET | `/clanwarleagues/wars/{warTag}` | `WarLeagueWar` (alias of `CurrentWar`) |

### Returned data

`WarLeagueWar` has exactly the shape of `CurrentWar`: war `state`, timing
fields, `clan` and `opponent` (`WarClan` with `members` and `attacks`), plus
the war `tag` and `war_type`.

## Players

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `player_get(player_tag)` | GET | `/players/{playerTag}` | `Player` |
| `player_battle_log(player_tag, pagination=...)` | GET | `/players/{playerTag}/battlelog` | `BattleLog` — `PagedList[BattleLogEntry]` |
| `player_league_history(player_tag, pagination=...)` | GET | `/players/{playerTag}/leaguehistory` | `LeagueHistory` — `PagedList[LeagueHistorySeason]` |
| `player_verify_token(player_tag, token)` | POST | `/players/{playerTag}/verifytoken` | `VerifyTokenResponse` |

`player_verify_token` sends the JSON body `{"token": token}` and returns the
verification result. It is the only Clash of Clans endpoint that uses `POST`.

### Returned data

- **`Player`** — full profile: `tag`, `name`, `exp_level`, `trophies`,
  `best_trophies`, `donations`, `donations_received`, `clan` (`PlayerClan |
  None`), `league` (`League`), `league_tier` (`LeagueTier`),
  `builder_base_league` (`BuilderBaseLeague`), `role`, `war_preference`,
  `attack_wins`, `defense_wins`, `town_hall_level`, `town_hall_weapon_level`,
  `builder_hall_level`, `builder_base_trophies`, `best_builder_base_trophies`,
  `war_stars`, `legend_statistics` (`PlayerLegendStatistics`), `troops`,
  `heroes`, `hero_equipment`, `spells` (`list[PlayerItemLevel]`), `labels`
  (`list[Label]`), `achievements` (`list[PlayerAchievementProgress]`),
  `clan_capital_contributions`, `player_house` (`PlayerHouse`),
  `current_league_group_tag`, `current_league_season_id`,
  `previous_league_group_tag`, `previous_league_season_id`.
- **`BattleLogEntry`** — recent battle: `battle_type`, `attack` and `defense`
  (`BattleLogAttack` with `attacker_tag`, `defender_tag`, `stars`,
  `destruction_percentage`, `order`, `duration`) and `army_share`
  (`list[dict]`).
- **`LeagueHistorySeason`** — one legend season: `season_id`, `rank`,
  `trophies`, `league_tier` (`LeagueTier`) and an optional `id`.
- **`VerifyTokenResponse`** — `tag`, `token`, `status`.

## Leagues

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `leagues_list(pagination=...)` | GET | `/leagues` | `LeagueList` — `ItemList[League]` |
| `league_get(league_id)` | GET | `/leagues/{leagueId}` | `League` |
| `league_seasons(league_id, pagination=...)` | GET | `/leagues/{leagueId}/seasons` | `LeagueSeasonList` — `ItemList[LeagueSeason]` |
| `league_season_rankings(league_id, season_id, pagination=...)` | GET | `/leagues/{leagueId}/seasons/{seasonId}` | `LeagueSeasonRankingList` — `PagedList[PlayerRanking]` |
| `league_tiers_list(pagination=...)` | GET | `/leaguetiers` | `LeagueTierList` — `ItemList[LeagueTier]` |
| `league_tier_get(league_tier_id)` | GET | `/leaguetiers/{leagueTierId}` | `LeagueTier` |
| `capital_leagues_list(pagination=...)` | GET | `/capitalleagues` | `CapitalLeagueList` — `ItemList[CapitalLeague]` |
| `capital_league_get(league_id)` | GET | `/capitalleagues/{leagueId}` | `CapitalLeague` |
| `builder_base_leagues_list(pagination=...)` | GET | `/builderbaseleagues` | `BuilderBaseLeagueList` — `ItemList[BuilderBaseLeague]` |
| `builder_base_league_get(league_id)` | GET | `/builderbaseleagues/{leagueId}` | `BuilderBaseLeague` |
| `war_leagues_list(pagination=...)` | GET | `/warleagues` | `WarLeagueList` — `ItemList[WarLeague]` |
| `war_league_get(league_id)` | GET | `/warleagues/{leagueId}` | `WarLeague` |
| `league_group_get(league_group_tag, league_season_id)` | GET | `/leaguegroup/{leagueGroupTag}/{leagueSeasonId}` | `LeagueGroup` |

### Returned data

- **`League`** (`LeagueTier`, `CapitalLeague`, `BuilderBaseLeague`,
  `WarLeague` share the same shape) — `id`, `name`, `icon_urls` (`IconUrls`).
- **`LeagueSeason`** — `id` (`str | int`) and optional `name`.
- **`PlayerRanking`** — player entry used by league season rankings: `tag`,
  `name`, `exp_level`, `rank`, `previous_rank`, `trophies`, `league`
  (`League`), `clan` (`PlayerClan | None`), `attack_wins`, `defense_wins`,
  `builder_base_trophies`, `clan_points`.

`league_group_get` accepts the league group tag with or without a leading `#`.

## Locations and rankings

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `locations_list(pagination=...)` | GET | `/locations` | `LocationList` — `ItemList[Location]` |
| `location_get(location_id)` | GET | `/locations/{locationId}` | `Location` |
| `location_clan_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/clans` | `ClanRankingList` — `PagedList[ClanRanking]` |
| `location_player_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/players` | `PlayerRankingList` — `PagedList[PlayerRanking]` |
| `location_builder_base_clan_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/clans-builder-base` | `BuilderBaseClanRankingList` — `PagedList[BuilderBaseClanRanking]` |
| `location_builder_base_player_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/players-builder-base` | `BuilderBasePlayerRankingList` — `PagedList[BuilderBasePlayerRanking]` |
| `location_capital_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/capitals` | `CapitalClanRankingList` — `PagedList[CapitalClanRanking]` |

### Returned data

- **`Location`** — `id`, `name`, `is_country`, `country_code`.
- **`ClanRanking`** — `tag`, `name`, `rank`, `previous_rank`, `location`
  (`Location`), `clan_points`, `clan_level`, `badge_urls` (`IconUrls`),
  `members` (count). `BuilderBaseClanRanking` and `CapitalClanRanking` share
  the same fields.
- **`PlayerRanking`** — see above; `BuilderBasePlayerRanking` shares the same
  fields.

## Gold pass and labels

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `gold_pass_current_season()` | GET | `/goldpass/seasons/current` | `GoldPassSeason` |
| `player_labels(pagination=...)` | GET | `/labels/players` | `LabelList` — `ItemList[Label]` |
| `clan_labels(pagination=...)` | GET | `/labels/clans` | `LabelList` — `ItemList[Label]` |

### Returned data

- **`GoldPassSeason`** — `start_time` and `end_time`.
- **`Label`** — `id` and `name`; `LabelList` contains `items: list[Label]`.

## Model reference

| Model | Kind | Key fields |
| --- | --- | --- |
| `Location` | object | `id`, `name`, `is_country`, `country_code` |
| `Language` | object | `id`, `name` |
| `League` | object | `id`, `name`, `icon_urls` |
| `LeagueTier`, `BuilderBaseLeague`, `WarLeague`, `CapitalLeague` | subclasses of `League` | same fields |
| `Label` | object | `id`, `name` |
| `PlayerClan` | object | `tag`, `name`, `badge_id`, `clan_level` |
| `LegendSeason` | object | `id`, `rank`, `trophies` |
| `PlayerLegendStatistics` | object | legend trophies and current/previous/best seasons |
| `PlayerItemLevel` | object | `name`, `level`, `max_level`, `village` |
| `PlayerAchievementProgress` | object | `name`, `stars`, `value`, `target`, `completion_info`, `village` |
| `PlayerHouseElement` | object | `id`, `type` |
| `PlayerHouse` | object | `elements: list[PlayerHouseElement]` |
| `Player` | object | full player profile |
| `CapitalDistrict` | object | `id`, `name`, `district_hall_level` |
| `ClanCapital` | object | `capital_hall_level`, `districts` |
| `ClanMember` | object | member profile, league, ranks, donations, house |
| `Clan` | object | full clan profile |
| `ClanMemberList` | `PagedList` | paginated `ClanMember` |
| `ClanSearchResult` | `PagedList` | paginated `Clan` search results |
| `WarAttack` | object | attacker/defender tags, stars, destruction, order, duration |
| `WarMember` | object | war roster member with `attacks` |
| `WarClan` | object | clan side in a current war |
| `CurrentWar` | object | current war state |
| `WarLeagueWar` | alias of `CurrentWar` | war league war |
| `WarLogClan` | object | clan summary in war log |
| `WarLogEntry` | object | historical war entry |
| `WarLog` | `PagedList` | paginated `WarLogEntry` |
| `LeagueGroupMember` | object | `tag`, `name`, `town_hall_level` |
| `LeagueGroupClan` | object | clan in a league group with `members` |
| `LeagueGroupRound` | object | `war_tags: list[str]` |
| `LeagueGroup` | object | `state`, `season`, `clans`, `rounds` |
| `CapitalRaidSeason` | object | raid weekend summary and logs |
| `CapitalRaidSeasonList` | `PagedList` | paginated `CapitalRaidSeason` |
| `BattleLogAttack` | object | `attacker_tag`, `defender_tag`, `stars`, `destruction_percentage`, `order`, `duration` |
| `BattleLogEntry` | object | `battle_type`, `attack`, `defense`, `army_share` |
| `BattleLog` | `PagedList` | paginated `BattleLogEntry` |
| `LeagueHistorySeason` | object | `season_id`, `rank`, `trophies`, `league_tier`, `id` |
| `LeagueHistory` | `PagedList` | paginated `LeagueHistorySeason` |
| `VerifyTokenResponse` | object | `tag`, `token`, `status` |
| `LeagueSeason` | object | `id`, `name` |
| `LeagueSeasonList` | `ItemList` | `items: list[LeagueSeason]` |
| `LeagueList` | `ItemList` | `items: list[League]` |
| `LeagueTierList` | `ItemList` | `items: list[LeagueTier]` |
| `CapitalLeagueList` | `ItemList` | `items: list[CapitalLeague]` |
| `BuilderBaseLeagueList` | `ItemList` | `items: list[BuilderBaseLeague]` |
| `WarLeagueList` | `ItemList` | `items: list[WarLeague]` |
| `LocationList` | `ItemList` | `items: list[Location]` |
| `LabelList` | `ItemList` | `items: list[Label]` |
| `GoldPassSeason` | object | `start_time`, `end_time` |
| `ClanRanking` | object | `tag`, `name`, `rank`, `previous_rank`, `location`, `clan_points`, `clan_level`, `badge_urls`, `members` |
| `PlayerRanking` | object | `tag`, `name`, `exp_level`, `rank`, `previous_rank`, `trophies`, `league`, `clan`, attack/defense wins, builder base trophies, clan points |
| `ClanRankingList` | `PagedList` | paginated `ClanRanking` |
| `PlayerRankingList` | `PagedList` | paginated `PlayerRanking` |
| `BuilderBaseClanRanking` | subclass of `ClanRanking` | same fields |
| `BuilderBasePlayerRanking` | subclass of `PlayerRanking` | same fields |
| `CapitalClanRanking` | subclass of `ClanRanking` | same fields |
| `BuilderBaseClanRankingList` | `PagedList` | paginated `BuilderBaseClanRanking` |
| `BuilderBasePlayerRankingList` | `PagedList` | paginated `BuilderBasePlayerRanking` |
| `CapitalClanRankingList` | `PagedList` | paginated `CapitalClanRanking` |
| `LeagueSeasonRankingList` | `PagedList` | paginated `PlayerRanking` |
