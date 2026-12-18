# supercellkit documentation

`supercellkit` is a Python SDK for the official **Clash Royale**, **Brawl Stars**
and **Clash of Clans** APIs. It ships two complete client families that expose
the same methods, accept the same arguments and return the same Pydantic
models:

| Family | Import | HTTP library | Context manager |
| --- | --- | --- | --- |
| Asynchronous | `supercellkit` | `aiohttp` | `async with Client(token=...) as client:` |
| Synchronous | `supercellkit.sync` | `requests` | `with Client(token=...) as client:` |

| Game | Asynchronous client | Synchronous client | Reference |
| --- | --- | --- | --- |
| Clash Royale | `supercellkit.ClashRoyaleClient` (alias `ClashRoyalClient`) | `supercellkit.sync.ClashRoyaleClient` (alias `ClashRoyalClient`) | [Clash Royale](clash-royale.md) |
| Brawl Stars | `supercellkit.BrawlStarsClient` | `supercellkit.sync.BrawlStarsClient` | [Brawl Stars](brawl-stars.md) |
| Clash of Clans | `supercellkit.ClashOfClansClient` (alias `ClashofClansClient`) | `supercellkit.sync.ClashOfClansClient` (alias `ClashofClansClient`) | [Clash of Clans](clash-of-clans.md) |

The shortcuts `SyncClashRoyaleClient`, `SyncBrawlStarsClient` and
`SyncClashOfClansClient` are also exported from the top-level `supercellkit`
package.

## Installation

```bash
pip install supercellkit-python
```

Dependencies are `aiohttp>=3.9`, `pydantic>=2.0` and `requests>=2.31`.

Every client takes a Supercell API token. Tokens are created in the developer
portal of the game and are bound to the IP addresses listed there.

```python
from supercellkit import ClashRoyaleClient

# Asynchronous
async with ClashRoyaleClient(token="YOUR_TOKEN") as client:
    player = await client.player_get("#2PP")

# Synchronous
from supercellkit.sync import ClashRoyaleClient as SyncClashRoyaleClient

with SyncClashRoyaleClient(token="YOUR_TOKEN") as client:
    player = client.player_get("#2PP")
```

The asynchronous clients require an `async with` block; using them outside it
raises `RuntimeError`. The synchronous clients create their `requests.Session`
lazily, so a plain `SyncClashRoyaleClient(token=...).player_get("#2PP")` works,
but a `with` block (or an explicit `client.close()`) releases the session
immediately.

Both families accept an optional `timeout` keyword argument in seconds
(default `10.0`) that applies to the whole request.

## Shared behaviour

### Tags

All `player_tag`, `clan_tag`, `club_tag`, `tournament_tag`, `war_tag`,
`league_group_tag` arguments are normalised before being placed in the path:

```python
client.player_get("#PQLQ2R")    # /players/%23PQLQ2R
client.player_get("pqlq2r")     # /players/%23PQLQ2R
client.player_get("%23PQLQ2R")  # /players/%23PQLQ2R
```

Whitespace and a leading `#`/`%23` are optional, letters are upper-cased and the
`#` is URL-encoded as `%23`. Empty or malformed tags raise `ValueError`;
non-string tags raise `TypeError`.

### Pagination

List endpoints take an optional `pagination` argument typed as
`PaginationParams` (a `TypedDict` with `limit`, `after`, `before`). Python
argument names are converted to camelCase query parameters, and the pagination
mapping is expanded into `limit`/`after`/`before`.

```python
from supercellkit import ClashRoyaleClient, PaginationParams

async with ClashRoyaleClient(token="YOUR_TOKEN") as client:
    page = await client.clan_members(
        "#2PP",
        pagination=PaginationParams(limit=10, after="cursor"),
    )

    print(page.items)
    print(page.paging.cursors.after)
```

Rules validated before the request is sent:

- `limit` must be a positive integer;
- `after` and `before` are mutually exclusive;
- unknown pagination keys raise `ValueError`.

Paginated responses have the shape:

```json
{
  "items": [],
  "paging": {
    "cursors": {
      "after": "next-cursor",
      "before": "previous-cursor"
    }
  }
}
```

and are modelled as `PagedList[T]` (`items` plus `paging`). A few catalogue
endpoints (for example `leagues_list`, `league_tiers_list`, `locations_list`,
`player_labels` and `clan_labels` in Clash of Clans) return only
`{"items": [...]}` and are modelled as `ItemList[T]` (`items` plus an optional
`paging`). The Brawl Stars brawler catalogue uses a dedicated `BrawlerList`
model with the same `items` shape.

### Models

All response models inherit from `SupercellModel`, which:

- converts camelCase JSON keys to snake_case Python attributes
  (`bestTrophies` → `best_trophies`, `expLevel` → `exp_level`);
- accepts both the camelCase alias and the snake_case field name in Python;
- ignores unknown fields, so new fields added by Supercell do not break code.

Each endpoint reference below lists the exact model returned, the fields it
contains and whether the payload is paginated, a plain item list, or a bare
JSON array.

### Errors and retries

All API failures raise an exception from `supercellkit` that inherits from
`SupercellAPIError` and exposes `status`, `reason` and `message`:

| HTTP status | Exception | Meaning |
| --- | --- | --- |
| 400 | `BadRequestError` | Malformed request or query parameters |
| 401 / 403 | `AuthError` | Missing/invalid token or IP not whitelisted |
| 404 | `NotFoundError` | Resource does not exist; `path` is also stored |
| 429 | `RateLimitError` | Rate limit exceeded; `retry_after` is in seconds |
| 500 | `ServerError` | Server-side failure |
| 503 | `MaintenanceError` | Service under maintenance |

`RateLimitError`, `ServerError` and `MaintenanceError` are retried up to three
attempts with exponential backoff (`base_delay`, `2 * base_delay`). A numeric
or HTTP-date `Retry-After` header is honoured instead of the backoff delay.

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

The retry and error policy is identical for the asynchronous and synchronous
clients.
