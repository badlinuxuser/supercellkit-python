"""Integration tests for the async HTTP transport.

A real local aiohttp server is started on an ephemeral port. This verifies URL
building, bearer auth, tag encoding, query parameters, Pydantic JSON
validation, error mapping and retry behaviour without touching the real
Supercell APIs.
"""

from __future__ import annotations

import unittest

from aiohttp import web
from aiohttp.test_utils import TestServer
from pydantic import ValidationError

from supercellkit import (
    AuthError,
    BadRequestError,
    BrawlStarsClient,
    ClashOfClansClient,
    ClashRoyaleClient,
    NotFoundError,
    PaginationParams,
    RateLimitError,
)
from supercellkit.models import clash_royale as cr

CLAN_MEMBER = {
    "tag": "#P",
    "name": "Member",
    "expLevel": 10,
    "trophies": 100,
    "arena": {"id": 1, "name": "Arena"},
    "role": "member",
    "lastSeen": "2026-01-01T00:00:00Z",
    "clanRank": 1,
    "previousClanRank": 2,
    "donations": 10,
    "donationsReceived": 20,
    "clanChestPoints": 30,
}


class TransportTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.seen: list[dict] = []

        async def handler(request: web.Request) -> web.StreamResponse:
            path = request.raw_path.split("?", 1)[0]
            self.seen.append(
                {
                    "method": request.method,
                    "path": path,
                    "path_qs": request.path_qs,
                    "auth": request.headers.get("Authorization"),
                    "body": (
                        await request.json()
                        if request.method == "POST"
                        else None
                    ),
                }
            )

            if path == "/v1/clans/%23ABC/members":
                return web.json_response(
                    {
                        "items": [CLAN_MEMBER],
                        "paging": {"cursors": {"after": "next-cursor"}},
                    }
                )

            if path == "/v1/players/%23ABC/verifytoken":
                return web.json_response(
                    {"tag": "#ABC", "token": "tok", "status": "ok"}
                )

            if path == "/v1/players/%23BAD":
                return web.json_response(
                    {"reason": "badRequest", "message": "bad"},
                    status=400,
                )
            if path == "/v1/players/%23FORBIDDEN":
                return web.json_response(
                    {"reason": "accessDenied", "message": "forbidden"},
                    status=403,
                )
            if path == "/v1/players/%23MISSING":
                return web.json_response(
                    {"reason": "notFound", "message": "missing"},
                    status=404,
                )
            if path == "/v1/players/%23LIMITED":
                return web.json_response(
                    {"reason": "rateLimit", "message": "slow down"},
                    status=429,
                    headers={"Retry-After": "0"},
                )
            if path == "/v1/players/%23BROKEN":
                return web.Response(
                    text="this is not json",
                    content_type="application/json",
                )
            if path == "/v1/players/%23INVALID":
                return web.json_response({"tag": "#INVALID"})
            if path == "/v1/raw":
                return web.json_response({"raw": True})
            if path == "/v1/players/%23PLAIN":
                return web.json_response({"tag": "#PLAIN"})

            return web.json_response(
                {"reason": "notFound", "message": path},
                status=404,
            )

        app = web.Application()
        app.router.add_route("*", "/{tail:.*}", handler)
        self.server = TestServer(app)
        await self.server.start_server()
        base_url = str(self.server.make_url("/v1")).rstrip("/")

        class TestClashRoyaleClient(ClashRoyaleClient):
            BASE_URL = base_url

        class TestBrawlStarsClient(BrawlStarsClient):
            BASE_URL = base_url

        class TestClashOfClansClient(ClashOfClansClient):
            BASE_URL = base_url

        self.cr_client = TestClashRoyaleClient
        self.bs_client = TestBrawlStarsClient
        self.coc_client = TestClashOfClansClient

    async def asyncTearDown(self) -> None:
        await self.server.close()

    def test_empty_token_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.cr_client(token="")

    async def test_client_requires_context_manager(self) -> None:
        client = self.cr_client(token="secret")
        with self.assertRaises(RuntimeError):
            await client.player_get("#abc")

    async def test_url_auth_query_and_model_validation(self) -> None:
        async with self.cr_client(token="secret") as client:
            page = await client.clan_members(
                "#abc",
                pagination=PaginationParams(limit=2, after="cursor"),
            )

        self.assertIsInstance(page, cr.ClanMemberList)
        self.assertEqual(page.items[0].name, "Member")
        self.assertEqual(page.items[0].previous_clan_rank, 2)
        self.assertEqual(page.paging.cursors.after, "next-cursor")

        request = self.seen[-1]
        self.assertEqual(request["method"], "GET")
        self.assertEqual(
            request["path_qs"],
            "/v1/clans/%23ABC/members?limit=2&after=cursor",
        )
        self.assertEqual(request["auth"], "Bearer secret")

    async def test_post_json_body_and_model_validation(self) -> None:
        async with self.coc_client(token="secret") as client:
            response = await client.player_verify_token("#abc", "tok")

        self.assertEqual(response.status, "ok")
        self.assertEqual(response.token, "tok")

        request = self.seen[-1]
        self.assertEqual(request["method"], "POST")
        self.assertEqual(request["path"], "/v1/players/%23ABC/verifytoken")
        self.assertEqual(request["body"], {"token": "tok"})

    async def test_error_mapping(self) -> None:
        async with self.cr_client(token="secret") as client:
            with self.assertRaises(BadRequestError) as bad:
                await client.player_get("#BAD")
            self.assertEqual(bad.exception.status, 400)
            self.assertEqual(bad.exception.reason, "badRequest")

            with self.assertRaises(AuthError) as forbidden:
                await client.player_get("#FORBIDDEN")
            self.assertEqual(forbidden.exception.status, 403)

            with self.assertRaises(NotFoundError) as missing:
                await client.player_get("#MISSING")
            self.assertEqual(missing.exception.status, 404)
            self.assertEqual(missing.exception.path, "/players/%23MISSING")

    async def test_rate_limit_is_retried(self) -> None:
        async with self.cr_client(token="secret") as client:
            with self.assertRaises(RateLimitError) as limited:
                await client.player_get("#LIMITED")

        self.assertEqual(limited.exception.status, 429)
        self.assertEqual(limited.exception.retry_after, 0.0)
        self.assertEqual(len(self.seen), 3)

    async def test_invalid_json_and_invalid_model_raise_validation_error(
        self,
    ) -> None:
        async with self.cr_client(token="secret") as client:
            with self.assertRaises(ValidationError):
                await client.player_get("#BROKEN")
            with self.assertRaises(ValidationError):
                await client.player_get("#INVALID")

    async def test_raw_json_when_no_model_is_requested(self) -> None:
        async with self.cr_client(token="secret") as client:
            raw = await client._get("/raw")

        self.assertEqual(raw, {"raw": True})
        self.assertEqual(self.seen[-1]["path"], "/v1/raw")

    async def test_bs_and_coc_clients_use_same_transport(self) -> None:
        async with self.bs_client(token="secret") as client:
            # The test server has no /brawlers route, so this exercises the
            # shared transport's error path rather than a specific model.
            with self.assertRaises(NotFoundError):
                await client.brawlers_list()

        async with self.coc_client(token="secret") as client:
            with self.assertRaises(NotFoundError):
                await client.gold_pass_current_season()


if __name__ == "__main__":
    unittest.main()
