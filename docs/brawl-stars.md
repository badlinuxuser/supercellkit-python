# Brawl Stars API

- **Async client:** `from supercellkit import BrawlStarsClient`
- **Sync client:** `from supercellkit.sync import BrawlStarsClient`
- **Base URL:** `https://api.brawlstars.com/v1`

All Brawl Stars endpoints are `GET` requests. List endpoints accept an
optional `pagination: PaginationParams` argument and return
`PagedList[T]` models (`items` + `paging.cursors`), except `brawlers_list`
which returns the catalogue object `{"items": [...]}` without pagination.

```python
from supercellkit import BrawlStarsClient, PaginationParams

async with BrawlStarsClient(token="YOUR_TOKEN") as client:
    player = await client.player_get("#2PP")
    print(player.name, player.trophies, len(player.brawlers))

    club = await client.club_get("#2CVJ2Q")
    print(club.name, club.trophies)

    rankings = await client.country_player_rankings(
        "RU",
        pagination=PaginationParams(limit=10),
    )
    print(rankings.items[0].name, rankings.items[0].trophies)
```

Synchronous usage:

```python
from supercellkit.sync import BrawlStarsClient

with BrawlStarsClient(token="YOUR_TOKEN") as client:
    player = client.player_get("#2PP")
```

## Players

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `player_get(player_tag)` | GET | `/players/{playerTag}` | `Player` |
| `player_battle_log(player_tag, pagination=...)` | GET | `/players/{playerTag}/battlelog` | `PlayerBattleLog` — `PagedList[BattleList]` |

### Returned data

- **`Player`** — full profile:
  - identity: `tag`, `name`, `name_color` (string or `list[NameColor]`),
    `exp_level`, `exp_points`;
  - trophies: `trophies`, `highest_trophies`, `highest_power_play_points`;
  - victories and records: `is_qualified_from_championship_challenge`,
    `three_vs_three_victories` (API field `3vs3Victories`), `solo_victories`,
    `duo_victories`, `best_robo_rumble_time`, `best_time_as_big_brawler`;
  - `club` (`MemberOfClub | None`, with `tag` and `name`);
  - `brawlers` (`list[Brawler]`). Each `Brawler` has `id`, `name`, `power`,
    `rank`, `trophies`, `highest_trophies`, `star_powers` (`list[StarPower]`)
    and `gadgets` (`list[Gadget]`).
- **`PlayerBattleLog`** — paginated list of `BattleList` entries, where each
  entry represents one recent battle:
  - `battle_time`: timestamp of the battle;
  - `event`: `Event` or `list[Event]`, with `id`, `mode`, `map`;
  - `battle`: `Battle` or `list[Battle]`, with `mode`, `type`, `rank`,
    `trophy_change` and `players` (`list[BattleLogTeam]`);
  - `BattleLogTeam` has `tag`, `name` and `brawler` (`BattleLogBrawler` or
    `list[BattleLogBrawler]`, each with `id`, `name`, `power`, `trophies`).

The array-or-object unions (`name_color`, `event`, `battle`, `brawler`) accept
both forms returned by different Brawl Stars API revisions.

## Clubs

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `club_get(club_tag)` | GET | `/clubs/{clubTag}` | `Club` |
| `club_members(club_tag, pagination=...)` | GET | `/clubs/{clubTag}/members` | `ClubMemberList` — `PagedList[ClubMember]` |

### Returned data

- **`Club`** — `tag`, `name`, `description`, `type`, `trophies`,
  `required_trophies`, `members` (`list[ClubMember]`).
- **`ClubMember`** — `tag`, `name`, `trophies`, `role`, `name_color` (string,
  `list[NameColor]` or `None`).

## Brawlers

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `brawlers_list()` | GET | `/brawlers` | `BrawlerList` |

### Returned data

- **`BrawlerList`** — `items: list[Brawler]` with the global brawler catalogue:
  `id`, `name`, `power`, `rank`, `trophies`, `highest_trophies`, `star_powers`
  (`list[StarPower]`, each `id`/`name`) and `gadgets` (`list[Gadget]`, each
  `id`/`name`).

`StarPowers` and `Gadgets` are aliases for `StarPower` and `Gadget`.

## Country rankings

The `country_code` argument accepts a two-letter country code or `global`.
All three endpoints accept `pagination: PaginationParams`.

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `country_player_rankings(country_code, pagination=...)` | GET | `/rankings/{countryCode}/players` | `RankingPlayerList` — `PagedList[RankingPlayer]` |
| `country_club_rankings(country_code, pagination=...)` | GET | `/rankings/{countryCode}/clubs` | `RankingClubList` — `PagedList[RankingClub]` |
| `country_brawler_rankings(country_code, brawler_id, pagination=...)` | GET | `/rankings/{countryCode}/brawlers/{brawlerId}` | `RankingBrawlerList` — `PagedList[RankingBrawler]` |

### Returned data

- **`RankingPlayer`** — `tag`, `name`, `name_color`, `trophies`, `rank`,
  `club` (`MemberOfClub | None`).
- **`RankingClub`** — `tag`, `name`, `trophies`, `rank`, `member_count`
  (accepts both `memberCount` and `membercount` JSON keys).
- **`RankingBrawler`** — `tag`, `name`, `name_color`, `trophies`,
  `club` (`MemberOfClub | None`).

The response envelope is the standard paginated shape:

```json
{
  "items": [
    {
      "tag": "#ABC",
      "name": "Player",
      "trophies": 12000,
      "rank": 1,
      "club": {"tag": "#CLUB", "name": "Club"}
    }
  ],
  "paging": {"cursors": {"after": "next", "before": "prev"}}
}
```

## Model reference

| Model | Kind | Key fields |
| --- | --- | --- |
| `NameColor` | object | `id`, `icon` |
| `MemberOfClub` | object | `tag`, `name` |
| `StarPower` (`StarPowers`) | object | `id`, `name` |
| `Gadget` (`Gadgets`) | object | `id`, `name` |
| `Brawler` | object | `id`, `name`, `power`, `rank`, trophies, star powers, gadgets |
| `BrawlerList` | object | `items: list[Brawler]` |
| `Player` | object | full player profile |
| `ClubMember` | object | `tag`, `name`, `trophies`, `role`, `name_color` |
| `Club` | object | club profile with `members` |
| `ClubMemberList` | `PagedList` | paginated `ClubMember` |
| `Event` | object | `id`, `mode`, `map` |
| `BattleLogBrawler` | object | `id`, `name`, `power`, `trophies` |
| `BattleLogTeam` | object | `tag`, `name`, `brawler` |
| `Battle` | object | `mode`, `type`, `rank`, `trophy_change`, `players` |
| `BattleList` | object | `battle_time`, `event`, `battle` |
| `PlayerBattleLog` | `PagedList` | paginated `BattleList` |
| `RankingPlayer` | object | `tag`, `name`, `trophies`, `rank`, `club` |
| `RankingClub` | object | `tag`, `name`, `trophies`, `rank`, `member_count` |
| `RankingBrawler` | object | `tag`, `name`, `trophies`, `club` |
| `RankingPlayerList` | `PagedList` | paginated `RankingPlayer` |
| `RankingClubList` | `PagedList` | paginated `RankingClub` |
| `RankingBrawlerList` | `PagedList` | paginated `RankingBrawler` |
