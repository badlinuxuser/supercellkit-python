# Clash Royale API

- **Async client:** `from supercellkit import ClashRoyaleClient` (alias
  `ClashRoyalClient`)
- **Sync client:** `from supercellkit.sync import ClashRoyaleClient` (alias
  `ClashRoyalClient`)
- **Base URL:** `https://api.clashroyale.com/v1`

All Clash Royale endpoints are `GET` requests. List endpoints accept an
optional `pagination: PaginationParams` argument and return
`PagedList[T]` models (`items` + `paging.cursors`).

```python
from supercellkit import ClashRoyaleClient, PaginationParams

async with ClashRoyaleClient(token="YOUR_TOKEN") as client:
    player = await client.player_get("#2PP")
    print(player.name, player.trophies, player.arena.name)

    members = await client.clan_members(
        "#2PP",
        pagination=PaginationParams(limit=10),
    )
    print(members.items[0].name)
    print(members.paging.cursors.after)
```

The synchronous client has the same methods, without `await`:

```python
from supercellkit.sync import ClashRoyaleClient

with ClashRoyaleClient(token="YOUR_TOKEN") as client:
    player = client.player_get("#2PP")
```

## Clans

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `clans_list(...)` | GET | `/clans` | `ClanSearchResult` — `PagedList[ClanSearchItem]` |
| `clan_get(clan_tag)` | GET | `/clans/{clanTag}` | `Clan` |
| `clan_members(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/members` | `ClanMemberList` — `PagedList[ClanMember]` |
| `clan_war_log(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/warlog` | `WarLog` — `PagedList[War]` |
| `clan_current_war(clan_tag)` | GET | `/clans/{clanTag}/currentwar` | `WarCurrent` |
| `clan_current_river_race(clan_tag)` | GET | `/clans/{clanTag}/currentriverrace` | `RiverRace` |
| `clan_river_race_log(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/riverracelog` | `RiverRaceLog` — `PagedList[RiverRaceLogEntry]` |

`clans_list` query arguments (all optional, `snake_case` is converted to
`camelCase`): `name`, `location_id`, `min_members`, `max_members`, `min_score`,
`max_score` and `pagination`.

### Returned data

- **`ClanSearchItem`** — light clan entry: `tag`, `name`, `type`, `location`
  (`Location`), `badge_id`, `clan_score`, `members`, `required_trophies`,
  `donations_per_week`, `clan_chest_level`, `clan_chest_max_level`,
  `clan_chest_status`.
- **`Clan`** — full clan profile: `tag`, `name`, `type`, `badge_id`,
  `clan_score`, `required_trophies`, `donations_per_week`,
  `clan_war_trophies`, `clan_chest_level`, `clan_chest_max_level`, `members`
  (count), `location` (`Location`), `description`, `clan_chest_status`,
  `clan_chest_points` and `member_list` (`list[ClanMember]`).
- **`ClanMember`** — `tag`, `name`, `exp_level`, `trophies`, `arena`
  (`Arena`), `role`, `last_seen`, `clan_rank`, `previous_clan_rank`,
  `donations`, `donations_received`, `clan_chest_points`.
- **`War`** — one entry of the clan war log: `season_id`, `created_date`,
  `participants` (`list[WarParticipant]`), `standings` (`list[WarClan]`).
  `WarParticipant` has `tag`, `name`, `cards_earned`, `battles_played`,
  `collection_day_battles_played`, `wins`, `number_of_battles`; `WarClan` has
  `tag`, `name`, `badge_id`, `clan_score`, `participants`, `crowns`,
  `battles_remaining`, `battles_played`, `wins`.
- **`WarCurrent`** — current classic war state: `state`, `war_end_time`,
  `clan` (`WarClan`), `participants` (`list[WarParticipant]`) and `clans`
  (`list[WarClan]`).
- **`RiverRace`** — current river race: `state`, `war_end_time`,
  `collection_end_time`, `clan` (`RiverRaceClan`), `participants`
  (`list[WarParticipant]`) and `clans` (`list[RiverRaceClan]`).
  `RiverRaceClan` contains `tag`, `name`, `badge_id`, `clan_score`, `fame`,
  `repair_points`, `finish_time` and `participants`
  (`list[RiverRaceClanParticipant]` with `tag`, `name`, `fame`,
  `repair_points`, `boat_attacks`, `decks_used`, `decks_used_today`).
- **`RiverRaceLogEntry`** — one historical river race: `season_id`,
  `created_date`, `standings` (`list[RiverRaceClan]`).

## Players

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `player_get(player_tag)` | GET | `/players/{playerTag}` | `PlayerDetail` |
| `player_upcoming_chests(player_tag)` | GET | `/players/{playerTag}/upcomingchests` | `ChestList` |
| `player_battle_log(player_tag)` | GET | `/players/{playerTag}/battlelog` | `list[BattleLogEntry]` |

### Returned data

- **`PlayerDetail`** — full player profile:
  - identity and ladder: `tag`, `name`, `exp_level`, `trophies`,
    `best_trophies`, `arena` (`Arena`), `wins`, `losses`, `battle_count`,
    `three_crown_wins`, `star_points`;
  - challenge and tournament stats: `challenge_cards_won`,
    `challenge_max_wins`, `tournament_cards_won`, `tournament_battle_count`;
  - clan and donations: `role`, `donations`, `donations_received`,
    `total_donations`, `war_day_wins`, `clan_cards_collected`, `clan`
    (`ClanBase | None`);
  - collections: `league_statistics` (`PlayerLeagueStatistics`),
    `achievements` (`list[PlayerAchievement]`), `badges`
    (`list[PlayerBadge]`), `cards` (`list[Card]`),
    `current_favourite_card` (`Card`).
- **`ChestList`** — `items: list[Chest]`; each `Chest` has `index` and `name`.
  The API returns this endpoint without pagination metadata.
- **`BattleLogEntry`** — one recent battle: `type`, `battle_time`,
  `is_ladder_tournament`, `arena` (`Arena`), `game_mode` (`GameMode`),
  `deck_selection`, `team` and `opponent` (`list[BattleLogTeam]`). Each
  `BattleLogTeam` contains `tag`, `name`, `starting_trophies`,
  `trophy_change`, `crowns`, `king_tower_hit_points`,
  `princess_towers_hit_points`, `clan` (`ClanBase | None`) and `cards`
  (`list[Card]`).
  **Note:** this endpoint returns a bare JSON array, not an object with
  `items`. The SDK validates it with `TypeAdapter(list[BattleLogEntry])` and
  the method returns `list[BattleLogEntry]` directly.

Example:

```python
battles = await client.player_battle_log("#2PP")
for battle in battles:
    print(battle.type, battle.battle_time, len(battle.team))
```

## Tournaments

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `tournaments_list(name=..., pagination=...)` | GET | `/tournaments` | `TournamentSearchResult` — `PagedList[Tournament]` |
| `tournament_get(tournament_tag)` | GET | `/tournaments/{tournamentTag}` | `TournamentDetail` |
| `global_tournaments(pagination=...)` | GET | `/globaltournaments` | `TournamentSearchResult` — `PagedList[Tournament]` |

### Returned data

- **`Tournament`** — open tournament summary: `tag`, `type`, `status`,
  `level_cap`, `first_place_card_prize`, `creator_tag`, `name`,
  `description`, `capacity`, `max_capacity`, `preparation_duration`,
  `duration`, `created_time`, `game_mode` (`GameMode`).
- **`TournamentDetail`** — extends `Tournament` with `started_time` and
  `members_list` (`list[TournamentPlayer]`). `TournamentPlayer` has `tag`,
  `name`, `score`, `rank` and `clan` (`ClanBase | None`).

## Cards

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `cards_list(pagination=...)` | GET | `/cards` | `CardList` — `PagedList[Card]` |

### Returned data

- **`Card`** — `name`, `id`, `level`, `count`, `max_level`, `icon_urls`
  (`IconUrls` with `small`, `medium`, `large`).

## Locations and rankings

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `locations_list(pagination=...)` | GET | `/locations` | `LocationList` — `PagedList[Location]` |
| `location_get(location_id)` | GET | `/locations/{locationId}` | `Location` |
| `location_clan_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/clans` | `ClanRankingList` — `PagedList[ClanRanked]` |
| `location_player_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/players` | `PlayerRankingList` — `PagedList[PlayerRanked]` |
| `location_clan_war_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/clanwars` | `ClanWarsRankingList` — `PagedList[ClanWarRanked]` |

### Returned data

- **`Location`** — `id`, `name`, `is_country`, `country_code` (for countries).
- **`ClanRanked`** (`ClanWarRanked` shares the same fields) — `tag`, `name`,
  `rank`, `previous_rank`, `location` (`Location`), `clan_score`, `badge_id`,
  `members` (count).
- **`PlayerRanked`** — `tag`, `name`, `exp_level`, `trophies`, `rank`,
  `previous_rank`, `clan` (`ClanBase | None`), `arena` (`Arena`).

## Model reference

| Model | Kind | Key fields |
| --- | --- | --- |
| `Arena` | object | `id`, `name` |
| `GameMode` | object | `id`, `name` |
| `Location` | object | `id`, `name`, `is_country`, `country_code` |
| `ClanBase` | object | `tag`, `name`, `badge_id` |
| `ClanMember` | object | player info, role, ranks, donations |
| `Clan` | object | full clan profile and `member_list` |
| `ClanSearchItem` | object | light clan search entry |
| `Card` | object | `name`, `id`, `level`, `count`, `max_level`, `icon_urls` |
| `SeasonStatistics` | object | `id`, `trophies`, `best_trophies` |
| `PlayerLeagueStatistics` | object | `current_season`, `previous_season`, `best_season` |
| `PlayerAchievement` | object | `name`, `stars`, `value`, `target`, `info` |
| `PlayerBadge` | object | `name`, `level`, `max_level`, `progress` |
| `PlayerDetail` | object | full player profile |
| `Tournament` | object | tournament summary |
| `TournamentPlayer` | object | tournament participant |
| `TournamentDetail` | object | tournament summary + `members_list` |
| `BattleLogTeam` | object | one battle side with `cards` and `crowns` |
| `BattleLogEntry` | object | one battle log entry |
| `WarParticipant` | object | war participant stats |
| `RiverRaceClanParticipant` | object | river race participant |
| `RiverRaceClan` | object | river race clan with participants |
| `RiverRaceLogEntry` | object | historical river race |
| `RiverRace` | object | current river race |
| `WarClan` (`WarStandingClan`) | object | classic war clan standing |
| `WarCurrent` | object | current classic war |
| `War` | object | historical war log entry |
| `ClanRanked` | object | ranked clan |
| `ClanWarRanked` | object | ranked clan by clan wars |
| `PlayerRanked` | object | ranked player |
| `Chest` | object | `index`, `name` |
| `ChestList` | object | `items: list[Chest]` |
| `ClanMemberList` | `PagedList` | paginated `ClanMember` |
| `ClanSearchResult` | `PagedList` | paginated `ClanSearchItem` |
| `ClanRankingList` | `PagedList` | paginated `ClanRanked` |
| `ClanWarsRankingList` | `PagedList` | paginated `ClanWarRanked` |
| `TournamentSearchResult` | `PagedList` | paginated `Tournament` |
| `PlayerRankingList` | `PagedList` | paginated `PlayerRanked` |
| `CardList` | `PagedList` | paginated `Card` |
| `LocationList` | `PagedList` | paginated `Location` |
| `RiverRaceLog` | `PagedList` | paginated `RiverRaceLogEntry` |
| `WarLog` | `PagedList` | paginated `War` |
