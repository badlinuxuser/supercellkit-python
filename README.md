# supercellkit

Asynchronous Python SDK for the official **Clash Royale**, **Brawl Stars** and
**Clash of Clans** APIs.

The package is published on PyPI as [`supercellkit-python`](https://pypi.org/project/supercellkit-python/)
and imported as `supercellkit`.

> **Status:** the asynchronous clients are ready. The synchronous client
> (`supercellkit.sync`) is **not ready yet** and is planned for version 2. It is
> currently only a placeholder module.

## Features

- Async clients for all three Supercell games, built on `aiohttp`.
- Typed Pydantic v2 models with camelCase-to-snake_case conversion.
- Automatic tag normalisation (`#PQLQ2R`, `pqlq2r` and `%23PQLQ2R` all work).
- Shared pagination helper (`PaginationParams`) with cursor validation.
- Typed exceptions for API errors and automatic retries for transient failures
  (HTTP 429, 500 and 503).
- Python 3.14+ support.

## Installation

```bash
pip install supercellkit-python
```

Dependencies: `aiohttp>=3.9` and `pydantic>=2.0`.

## Quick start

You need a Supercell API token from the [developer portal](https://developer.clashroyale.com/)
(or the equivalent portal for the other games). Tokens are IP-whitelisted.

```python
import asyncio

from supercellkit import ClashRoyaleClient


async def main() -> None:
    async with ClashRoyaleClient(token="YOUR_TOKEN") as client:
        player = await client.player_get("#2PP")
        print(player.name, player.trophies, player.clan)


asyncio.run(main())
```

Clients must be used as asynchronous context managers. Using a client outside
an `async with` block raises `RuntimeError`.

### Brawl Stars

```python
from supercellkit import BrawlStarsClient

async with BrawlStarsClient(token="YOUR_TOKEN") as client:
    player = await client.player_get("#2PP")
    club = await client.club_get("#2CVJ2Q")
    rankings = await client.country_player_rankings("RU")
```

### Clash of Clans

```python
from supercellkit import ClashOfClansClient

async with ClashOfClansClient(token="YOUR_TOKEN") as client:
    player = await client.player_get("#2PP")
    clan = await client.clan_get("#2PP")
    war = await client.clan_current_war("#2PP")
```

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
| 400 | `BadRequestError` | Malformed request or parameters |
| 401 / 403 | `AuthError` | Missing/invalid token or IP not whitelisted |
| 404 | `NotFoundError` | Resource not found (`path` is also available) |
| 429 | `RateLimitError` | Rate limit exceeded (`retry_after` in seconds) |
| 500 | `ServerError` | Server-side failure |
| 503 | `MaintenanceError` | Service under maintenance |

`RateLimitError`, `ServerError` and `MaintenanceError` are retried up to three
attempts with exponential backoff. A `Retry-After` response header is honoured.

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

### Clash Royale — `ClashRoyaleClient`

Base URL: `https://api.clashroyale.com/v1`

| Method | HTTP | Path |
| --- | --- | --- |
| `clans_list(...)` | GET | `/clans` |
| `clan_get(clan_tag)` | GET | `/clans/{clanTag}` |
| `clan_members(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/members` |
| `clan_war_log(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/warlog` |
| `clan_current_war(clan_tag)` | GET | `/clans/{clanTag}/currentwar` |
| `clan_current_river_race(clan_tag)` | GET | `/clans/{clanTag}/currentriverrace` |
| `clan_river_race_log(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/riverracelog` |
| `player_get(player_tag)` | GET | `/players/{playerTag}` |
| `player_upcoming_chests(player_tag)` | GET | `/players/{playerTag}/upcomingchests` |
| `player_battle_log(player_tag)` | GET | `/players/{playerTag}/battlelog` |
| `tournaments_list(name=..., pagination=...)` | GET | `/tournaments` |
| `tournament_get(tournament_tag)` | GET | `/tournaments/{tournamentTag}` |
| `global_tournaments(pagination=...)` | GET | `/globaltournaments` |
| `cards_list(pagination=...)` | GET | `/cards` |
| `locations_list(pagination=...)` | GET | `/locations` |
| `location_get(location_id)` | GET | `/locations/{locationId}` |
| `location_clan_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/clans` |
| `location_player_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/players` |
| `location_clan_war_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/clanwars` |

`ClashRoyalClient` is kept as an alias for `ClashRoyaleClient` for compatibility.

### Brawl Stars — `BrawlStarsClient`

Base URL: `https://api.brawlstars.com/v1`

| Method | HTTP | Path |
| --- | --- | --- |
| `player_get(player_tag)` | GET | `/players/{playerTag}` |
| `player_battle_log(player_tag, pagination=...)` | GET | `/players/{playerTag}/battlelog` |
| `club_get(club_tag)` | GET | `/clubs/{clubTag}` |
| `club_members(club_tag, pagination=...)` | GET | `/clubs/{clubTag}/members` |
| `brawlers_list()` | GET | `/brawlers` |
| `country_player_rankings(country_code, pagination=...)` | GET | `/rankings/{countryCode}/players` |
| `country_club_rankings(country_code, pagination=...)` | GET | `/rankings/{countryCode}/clubs` |
| `country_brawler_rankings(country_code, brawler_id, pagination=...)` | GET | `/rankings/{countryCode}/brawlers/{brawlerId}` |

### Clash of Clans — `ClashOfClansClient`

Base URL: `https://api.clashofclans.com/v1`

| Method | HTTP | Path |
| --- | --- | --- |
| `clans_search(...)` | GET | `/clans` |
| `clan_get(clan_tag)` | GET | `/clans/{clanTag}` |
| `clan_members(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/members` |
| `clan_war_log(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/warlog` |
| `clan_current_war(clan_tag)` | GET | `/clans/{clanTag}/currentwar` |
| `clan_current_war_league_group(clan_tag)` | GET | `/clans/{clanTag}/currentwar/leaguegroup` |
| `clan_capital_raid_seasons(clan_tag, pagination=...)` | GET | `/clans/{clanTag}/capitalraidseasons` |
| `war_league_war_get(war_tag)` | GET | `/clanwarleagues/wars/{warTag}` |
| `player_get(player_tag)` | GET | `/players/{playerTag}` |
| `player_battle_log(player_tag, pagination=...)` | GET | `/players/{playerTag}/battlelog` |
| `player_league_history(player_tag, pagination=...)` | GET | `/players/{playerTag}/leaguehistory` |
| `player_verify_token(player_tag, token)` | POST | `/players/{playerTag}/verifytoken` |
| `leagues_list(pagination=...)` | GET | `/leagues` |
| `league_get(league_id)` | GET | `/leagues/{leagueId}` |
| `league_seasons(league_id, pagination=...)` | GET | `/leagues/{leagueId}/seasons` |
| `league_season_rankings(league_id, season_id, pagination=...)` | GET | `/leagues/{leagueId}/seasons/{seasonId}` |
| `league_tiers_list(pagination=...)` | GET | `/leaguetiers` |
| `league_tier_get(league_tier_id)` | GET | `/leaguetiers/{leagueTierId}` |
| `capital_leagues_list(pagination=...)` | GET | `/capitalleagues` |
| `capital_league_get(league_id)` | GET | `/capitalleagues/{leagueId}` |
| `builder_base_leagues_list(pagination=...)` | GET | `/builderbaseleagues` |
| `builder_base_league_get(league_id)` | GET | `/builderbaseleagues/{leagueId}` |
| `war_leagues_list(pagination=...)` | GET | `/warleagues` |
| `war_league_get(league_id)` | GET | `/warleagues/{leagueId}` |
| `league_group_get(league_group_tag, league_season_id)` | GET | `/leaguegroup/{leagueGroupTag}/{leagueSeasonId}` |
| `locations_list(pagination=...)` | GET | `/locations` |
| `location_get(location_id)` | GET | `/locations/{locationId}` |
| `location_clan_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/clans` |
| `location_player_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/players` |
| `location_builder_base_clan_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/clans-builder-base` |
| `location_builder_base_player_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/players-builder-base` |
| `location_capital_rankings(location_id, pagination=...)` | GET | `/locations/{locationId}/rankings/capitals` |
| `gold_pass_current_season()` | GET | `/goldpass/seasons/current` |
| `player_labels(pagination=...)` | GET | `/labels/players` |
| `clan_labels(pagination=...)` | GET | `/labels/clans` |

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

## Synchronous API

The synchronous API under `supercellkit.sync` is **not implemented yet**. It is
planned for **version 2** and currently only contains placeholder modules. Use
the asynchronous clients in the meantime.

## Development

```bash
git clone https://github.com/ifuckingjoke/supercellkit.git
cd supercellkit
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
