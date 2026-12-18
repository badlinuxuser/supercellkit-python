# supercellkit

[![PyPI version](https://img.shields.io/pypi/v/supercellkit-python.svg)](https://pypi.org/project/supercellkit-python/)
[![Python versions](https://img.shields.io/pypi/pyversions/supercellkit-python.svg)](https://pypi.org/project/supercellkit-python/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Downloads](https://img.shields.io/pypi/dm/supercellkit-python.svg)](https://pypi.org/project/supercellkit-python/)

Asynchronous and synchronous Python SDK for the official **Clash Royale**,
**Brawl Stars** and **Clash of Clans** APIs.

The package is published on PyPI as
[`supercellkit-python`](https://pypi.org/project/supercellkit-python/) and
imported as `supercellkit`.

Both client families are complete and expose the same methods, arguments,
models, errors and retry policy:

| Family | Import | HTTP library | Context manager |
| --- | --- | --- | --- |
| Asynchronous | `supercellkit` | `aiohttp` | `async with Client(token=...) as client:` |
| Synchronous | `supercellkit.sync` | `requests` | `with Client(token=...) as client:` |

## Features

- Async clients (`aiohttp`) and sync clients (`requests`) for all three games.
- Typed Pydantic v2 models with camelCase-to-snake_case conversion.
- Automatic tag normalisation (`#PQLQ2R`, `pqlq2r` and `%23PQLQ2R` all work).
- Shared pagination helper (`PaginationParams`) with cursor validation.
- Typed exceptions for API errors and automatic retries for transient failures
  (HTTP 429, 500 and 503) with `Retry-After` support.
- Python 3.14+ support.

## Installation

```bash
pip install supercellkit-python
```

Dependencies: `aiohttp>=3.9`, `pydantic>=2.0` and `requests>=2.31`.

## Quick start

You need a Supercell API token from the [developer portal](https://developer.clashroyale.com/)
(or the equivalent portal for the other games). Tokens are IP-whitelisted.

### Asynchronous

```python
import asyncio

from supercellkit import ClashRoyaleClient


async def main() -> None:
    async with ClashRoyaleClient(token="YOUR_TOKEN") as client:
        player = await client.player_get("#2PP")
        print(player.name, player.trophies, player.clan)


asyncio.run(main())
```

Async clients must be used as asynchronous context managers. Using one outside
an `async with` block raises `RuntimeError`.

### Synchronous

```python
from supercellkit.sync import ClashRoyaleClient

with ClashRoyaleClient(token="YOUR_TOKEN") as client:
    player = client.player_get("#2PP")
    print(player.name, player.trophies, player.clan)
```

Sync clients create their `requests.Session` lazily. A `with` block closes the
session automatically, and calling `client.close()` explicitly is also
supported (it is safe to call more than once).

The synchronous clients are also available as top-level aliases:
`SyncClashRoyaleClient`, `SyncBrawlStarsClient` and `SyncClashOfClansClient`.

### Other games

```python
# Brawl Stars
from supercellkit import BrawlStarsClient

async with BrawlStarsClient(token="YOUR_TOKEN") as client:
    player = await client.player_get("#2PP")
    club = await client.club_get("#2CVJ2Q")
    rankings = await client.country_player_rankings("RU")

# Clash of Clans
from supercellkit import ClashOfClansClient

async with ClashOfClansClient(token="YOUR_TOKEN") as client:
    player = await client.player_get("#2PP")
    clan = await client.clan_get("#2PP")
    war = await client.clan_current_war("#2PP")
```

Both clients accept `timeout` (seconds, default `10.0`) in the constructor.

Client aliases kept for compatibility: `ClashRoyalClient` for
`ClashRoyaleClient`, and `ClashofClansClient` for `ClashOfClansClient`.

## Documentation

Detailed endpoint reference with parameters, returned models and every field:

- [Documentation index](docs/README.md) — shared behaviour, pagination,
  models, errors and retries
- [Clash Royale endpoints](docs/clash-royale.md) — 19 endpoints
- [Brawl Stars endpoints](docs/brawl-stars.md) — 8 endpoints
- [Clash of Clans endpoints](docs/clash-of-clans.md) — 35 endpoints

## Pagination

All list endpoints accept an optional `PaginationParams` mapping. `after` and
`before` are mutually exclusive, and `limit` must be positive; invalid values
raise `ValueError` before a request is sent.

```python
from supercellkit import ClashRoyaleClient, PaginationParams

async with ClashRoyaleClient(token="YOUR_TOKEN") as client:
    first_page = await client.clan_members(
        "#2PP",
        pagination=PaginationParams(limit=10),
    )

    next_cursor = first_page.paging.cursors.after
    if next_cursor:
        second_page = await client.clan_members(
            "#2PP",
            pagination=PaginationParams(limit=10, after=next_cursor),
        )
```

The same code works with `from supercellkit.sync import ClashRoyaleClient` and
without `await`.

## Tags

Player, clan, club, tournament and war tags are normalised automatically.
Whitespace and a leading `#`/`%23` are optional, letters are upper-cased, and
the `#` is URL-encoded as `%23`:

```python
await client.player_get("#pylq2r")   # -> /players/%23PYLQ2R
await client.player_get("PYLQ2R")    # -> /players/%23PYLQ2R
await client.player_get("%23PYLQ2R") # -> /players/%23PYLQ2R
```

Invalid or empty tags raise `ValueError`; non-string tags raise `TypeError`.

## Errors and retries

Every API error inherits from `SupercellAPIError` and exposes `status`,
`reason` and `message`.

| Status | Exception | Meaning |
| --- | --- | --- |
| 400 | `BadRequestError` | Malformed request or query parameters |
| 401 / 403 | `AuthError` | Missing/invalid token or IP not whitelisted |
| 404 | `NotFoundError` | Resource not found (`path` is also available) |
| 429 | `RateLimitError` | Rate limit exceeded (`retry_after` in seconds) |
| 500 | `ServerError` | Server-side failure |
| 503 | `MaintenanceError` | Service under maintenance |

`RateLimitError`, `ServerError` and `MaintenanceError` are retried up to three
attempts with exponential backoff. A numeric or HTTP-date `Retry-After`
response header is honoured. The behaviour is identical for async and sync
clients.

```python
from supercellkit import NotFoundError, RateLimitError, SupercellAPIError

try:
    await client.player_get("#INVALID")
except NotFoundError as exc:
    print(exc.path)
except RateLimitError as exc:
    print(exc.retry_after)
except SupercellAPIError as exc:
    print(exc.status, exc.reason, exc.message)
```

## Endpoints

Every method below exists on both the asynchronous client and its synchronous
counterpart in `supercellkit.sync`. See the [documentation](docs/README.md)
for full parameter lists and returned data.

### Clash Royale — `ClashRoyaleClient`

Base URL: `https://api.clashroyale.com/v1`

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `clans_list(...)` | GET | `/clans` | `ClanSearchResult` |
| `clan_get(clan_tag)` | GET | `/clans/{clanTag}` | `Clan` |
| `clan_members(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/members` | `ClanMemberList` |
| `clan_war_log(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/warlog` | `WarLog` |
| `clan_current_war(clan_tag)` | GET | `/clans/{clanTag}/currentwar` | `WarCurrent` |
| `clan_current_river_race(clan_tag)` | GET | `/clans/{clanTag}/currentriverrace` | `RiverRace` |
| `clan_river_race_log(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/riverracelog` | `RiverRaceLog` |
| `player_get(player_tag)` | GET | `/players/{playerTag}` | `PlayerDetail` |
| `player_upcoming_chests(player_tag)` | GET | `/players/{playerTag}/upcomingchests` | `ChestList` |
| `player_battle_log(player_tag)` | GET | `/players/{playerTag}/battlelog` | `list[BattleLogEntry]` |
| `tournaments_list(name=..., pagination=...)` | GET | `/tournaments` | `TournamentSearchResult` |
| `tournament_get(tournament_tag)` | GET | `/tournaments/{tournamentTag}` | `TournamentDetail` |
| `global_tournaments(pagination=...)` | GET | `/globaltournaments` | `TournamentSearchResult` |
| `cards_list(pagination=...)` | GET | `/cards` | `CardList` |
| `locations_list(pagination=...)` | GET | `/locations` | `LocationList` |
| `location_get(location_id)` | GET | `/locations/{locationId}` | `Location` |
| `location_clan_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/clans` | `ClanRankingList` |
| `location_player_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/players` | `PlayerRankingList` |
| `location_clan_war_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/clanwars` | `ClanWarsRankingList` |

`ClashRoyalClient` is kept as an alias for `ClashRoyaleClient`.

### Brawl Stars — `BrawlStarsClient`

Base URL: `https://api.brawlstars.com/v1`

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `player_get(player_tag)` | GET | `/players/{playerTag}` | `Player` |
| `player_battle_log(player_tag, pagination=...)` | GET | `/players/{playerTag}/battlelog` | `PlayerBattleLog` |
| `club_get(club_tag)` | GET | `/clubs/{clubTag}` | `Club` |
| `club_members(club_tag, pagination=...)` | GET | `/clubs/{clubTag}/members` | `ClubMemberList` |
| `brawlers_list()` | GET | `/brawlers` | `BrawlerList` |
| `country_player_rankings(country_code, pagination=...)` | GET | `/rankings/{countryCode}/players` | `RankingPlayerList` |
| `country_club_rankings(country_code, pagination=...)` | GET | `/rankings/{countryCode}/clubs` | `RankingClubList` |
| `country_brawler_rankings(country_code, brawler_id, pagination=...)` | GET | `/rankings/{countryCode}/brawlers/{brawlerId}` | `RankingBrawlerList` |

### Clash of Clans — `ClashOfClansClient`

Base URL: `https://api.clashofclans.com/v1`

| Method | HTTP | Path | Returns |
| --- | --- | --- | --- |
| `clans_search(...)` | GET | `/clans` | `ClanSearchResult` |
| `clan_get(clan_tag)` | GET | `/clans/{clanTag}` | `Clan` |
| `clan_members(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/members` | `ClanMemberList` |
| `clan_war_log(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/warlog` | `WarLog` |
| `clan_current_war(clan_tag)` | GET | `/clans/{clanTag}/currentwar` | `CurrentWar` |
| `clan_current_war_league_group(clan_tag)` | GET | `/clans/{clanTag}/currentwar/leaguegroup` | `LeagueGroup` |
| `clan_capital_raid_seasons(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/capitalraidseasons` | `CapitalRaidSeasonList` |
| `war_league_war_get(war_tag)` | GET | `/clanwarleagues/wars/{warTag}` | `WarLeagueWar` |
| `player_get(player_tag)` | GET | `/players/{playerTag}` | `Player` |
| `player_battle_log(player_tag, pagination=...)` | GET | `/players/{playerTag}/battlelog` | `BattleLog` |
| `player_league_history(player_tag, pagination=...)` | GET | `/players/{playerTag}/leaguehistory` | `LeagueHistory` |
| `player_verify_token(player_tag, token)` | POST | `/players/{playerTag}/verifytoken` | `VerifyTokenResponse` |
| `leagues_list(pagination=...)` | GET | `/leagues` | `LeagueList` |
| `league_get(league_id)` | GET | `/leagues/{leagueId}` | `League` |
| `league_seasons(league_id, pagination=...)` | GET | `/leagues/{leagueId}/seasons` | `LeagueSeasonList` |
| `league_season_rankings(league_id, season_id, pagination=...)` | GET | `/leagues/{leagueId}/seasons/{seasonId}` | `LeagueSeasonRankingList` |
| `league_tiers_list(pagination=...)` | GET | `/leaguetiers` | `LeagueTierList` |
| `league_tier_get(league_tier_id)` | GET | `/leaguetiers/{leagueTierId}` | `LeagueTier` |
| `capital_leagues_list(pagination=...)` | GET | `/capitalleagues` | `CapitalLeagueList` |
| `capital_league_get(league_id)` | GET | `/capitalleagues/{leagueId}` | `CapitalLeague` |
| `builder_base_leagues_list(pagination=...)` | GET | `/builderbaseleagues` | `BuilderBaseLeagueList` |
| `builder_base_league_get(league_id)` | GET | `/builderbaseleagues/{leagueId}` | `BuilderBaseLeague` |
| `war_leagues_list(pagination=...)` | GET | `/warleagues` | `WarLeagueList` |
| `war_league_get(league_id)` | GET | `/warleagues/{leagueId}` | `WarLeague` |
| `league_group_get(league_group_tag, league_season_id)` | GET | `/leaguegroup/{leagueGroupTag}/{leagueSeasonId}` | `LeagueGroup` |
| `locations_list(pagination=...)` | GET | `/locations` | `LocationList` |
| `location_get(location_id)` | GET | `/locations/{locationId}` | `Location` |
| `location_clan_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/clans` | `ClanRankingList` |
| `location_player_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/players` | `PlayerRankingList` |
| `location_builder_base_clan_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/clans-builder-base` | `BuilderBaseClanRankingList` |
| `location_builder_base_player_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/players-builder-base` | `BuilderBasePlayerRankingList` |
| `location_capital_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/capitals` | `CapitalClanRankingList` |
| `gold_pass_current_season()` | GET | `/goldpass/seasons/current` | `GoldPassSeason` |
| `player_labels(pagination=...)` | GET | `/labels/players` | `LabelList` |
| `clan_labels(pagination=...)` | GET | `/labels/clans` | `LabelList` |

## Models

Models live in the `supercellkit.models` package:

- `supercellkit.models.clash_royale`
- `supercellkit.models.brawl_stars`
- `supercellkit.models.clash_of_clans`
- `supercellkit.models` contains the shared base classes (`SupercellModel`,
  `PagedList`, `ItemList`, `SearchPaging`, `Cursors`, `IconUrls`).

JSON keys are converted to snake_case Python attributes automatically, for
example `bestTrophies` becomes `best_trophies` and `expLevel` becomes
`exp_level`. Unknown fields returned by the API are ignored.

```python
from supercellkit.models.clash_royale import PlayerDetail

raw = {"tag": "#2PP", "name": "Player", "expLevel": 10, ...}
player = PlayerDetail.model_validate(raw)
print(player.exp_level)
```

## Metadata

The top-level package exposes `__title__`, `__version__`, `__author__`,
`__license__` and `__url__`, together with all client classes, exceptions and
`PaginationParams`.

## Development

```bash
git clone https://github.com/badlinuxuser/supercellkit-python.git
cd supercellkit-python
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

Run the test suite with:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
