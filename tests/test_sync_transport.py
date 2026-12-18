"""Integration tests for the synchronous HTTP transport.

A local ``http.server`` instance runs on an ephemeral port. This verifies URL
building, bearer auth, tag encoding, query parameters, Pydantic JSON
validation, error mapping and retry behaviour without touching the real
Supercell APIs.
"""

from __future__ import annotations

import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from pydantic import ValidationError

from supercellkit import (
    AuthError,
    BadRequestError,
    NotFoundError,
    PaginationParams,
    RateLimitError,
)
from supercellkit.models import clash_royale as cr
from supercellkit.sync import (
    BrawlStarsClient,
    ClashOfClansClient,
    ClashRoyaleClient,
)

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

PLAYER = {
    "tag": "#ABC",
    "name": "Player",
    "expLevel": 10,
    "trophies": 100,
    "bestTrophies": 200,
    "arena": {"id": 1, "name": "Arena"},
    "wins": 1,
    "losses": 2,
    "battleCount": 3,
    "threeCrownWins": 4,
    "challengeCardsWon": 5,
    "challengeMaxWins": 6,
    "tournamentCardsWon": 7,
    "tournamentBattleCount": 8,
    "role": "member",
    "donations": 9,
    "donationsReceived": 10,
    "totalDonations": 11,
    "warDayWins": 12,
    "clanCardsCollected": 13,
    "leagueStatistics": {},
    "achievements": [],
    "badges": [],
    "cards": [],
    "currentFavouriteCard": {
        "name": "Knight",
        "id": 1,
        "level": 1,
        "count": 1,
        "maxLevel": 2,
        "iconUrls": {},
    },
    "starPoints": 14,
}


class _Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return

    def do_GET(self) -> None:
        self._handle()

    def do_POST(self) -> None:
        self._handle()

    def _handle(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)
        length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(length) if length else b""
        body = json.loads(raw_body) if raw_body else None

        state = self.server.state  # type: ignore[attr-defined]
        state["seen"].append(
            {
                "method": self.command,
                "path": path,
                "path_qs": self.path,
                "query": query,
                "auth": self.headers.get("Authorization"),
                "body": body,
            }
        )
        count = state["counts"].get(path, 0) + 1
        state["counts"][path] = count

        if path == "/v1/clans/%23ABC/members":
            self._json(
                200,
                {
                    "items": [CLAN_MEMBER],
                    "paging": {"cursors": {"after": "next-cursor"}},
                },
            )
        elif path == "/v1/players/%23ABC/verifytoken":
            self._json(200, {"tag": "#ABC", "token": "tok", "status": "ok"})
        elif path == "/v1/players/%23BAD":
            self._json(400, {"reason": "badRequest", "message": "bad"})
        elif path == "/v1/players/%23FORBIDDEN":
            self._json(403, {"reason": "accessDenied", "message": "forbidden"})
        elif path == "/v1/players/%23MISSING":
            self._json(404, {"reason": "notFound", "message": "missing"})
        elif path == "/v1/players/%23LIMITED":
            if count <= 2:
                self._json(
                    429,
                    {"reason": "rateLimit", "message": "slow down"},
                    headers={"Retry-After": "0"},
                )
            else:
                self._json(200, PLAYER)
        elif path == "/v1/players/%23ALWAYS":
            self._json(
                429,
                {"reason": "rateLimit", "message": "slow down"},
                headers={"Retry-After": "0"},
            )
        elif path == "/v1/players/%23BROKEN":
            self._raw(200, b"this is not json", "application/json")
        elif path == "/v1/players/%23INVALID":
            self._json(200, {"tag": "#INVALID"})
        elif path == "/v1/raw":
            self._json(200, {"raw": True})
        else:
            self._json(404, {"reason": "notFound", "message": path})

    def _json(
        self,
        status: int,
        payload: dict,
        *,
        headers: dict[str, str] | None = None,
    ) -> None:
        self._raw(
            status,
            json.dumps(payload).encode(),
            "application/json",
            headers=headers,
        )

    def _raw(
        self,
        status: int,
        body: bytes,
        content_type: str,
        *,
        headers: dict[str, str] | None = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)


class SyncTransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        cls.server.daemon_threads = True
        cls.server.state = {"seen": [], "counts": {}}  # type: ignore[attr-defined]
        cls.thread = threading.Thread(
            target=cls.server.serve_forever,
            daemon=True,
        )
        cls.thread.start()

        host, port = cls.server.server_address[:2]
        base_url = f"http://{host}:{port}/v1"
        cls.cr_client = type(
            "TestClashRoyaleClient",
            (ClashRoyaleClient,),
            {"BASE_URL": base_url},
        )
        cls.bs_client = type(
            "TestBrawlStarsClient",
            (BrawlStarsClient,),
            {"BASE_URL": base_url},
        )
        cls.coc_client = type(
            "TestClashOfClansClient",
            (ClashOfClansClient,),
            {"BASE_URL": base_url},
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def setUp(self) -> None:
        self.server.state["seen"].clear()  # type: ignore[attr-defined]
        self.server.state["counts"].clear()  # type: ignore[attr-defined]

    @property
    def seen(self) -> list[dict]:
        return self.server.state["seen"]  # type: ignore[attr-defined]

    def test_empty_token_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.cr_client(token="")

    def test_url_auth_query_and_model_validation(self) -> None:
        with self.cr_client(token="secret") as client:
            page = client.clan_members(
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

    def test_post_json_body_and_model_validation(self) -> None:
        with self.coc_client(token="secret") as client:
            response = client.player_verify_token("#abc", "tok")

        self.assertEqual(response.status, "ok")
        self.assertEqual(response.token, "tok")

        request = self.seen[-1]
        self.assertEqual(request["method"], "POST")
        self.assertEqual(request["path"], "/v1/players/%23ABC/verifytoken")
        self.assertEqual(request["body"], {"token": "tok"})

    def test_error_mapping(self) -> None:
        with self.cr_client(token="secret") as client:
            with self.assertRaises(BadRequestError) as bad:
                client.player_get("#BAD")
            self.assertEqual(bad.exception.status, 400)
            self.assertEqual(bad.exception.reason, "badRequest")

            with self.assertRaises(AuthError) as forbidden:
                client.player_get("#FORBIDDEN")
            self.assertEqual(forbidden.exception.status, 403)

            with self.assertRaises(NotFoundError) as missing:
                client.player_get("#MISSING")
            self.assertEqual(missing.exception.status, 404)
            self.assertEqual(missing.exception.path, "/players/%23MISSING")

    def test_rate_limit_is_retried(self) -> None:
        with patch("supercellkit._internal.retry.time.sleep") as sleep:
            with self.cr_client(token="secret") as client:
                player = client.player_get("#LIMITED")

        self.assertIsInstance(player, cr.PlayerDetail)
        self.assertEqual(player.name, "Player")
        limited = [
            request
            for request in self.seen
            if request["path"] == "/v1/players/%23LIMITED"
        ]
        self.assertEqual(len(limited), 3)
        sleep.assert_called()

    def test_rate_limit_exhausts_attempts(self) -> None:
        with patch("supercellkit._internal.retry.time.sleep") as sleep:
            with self.cr_client(token="secret") as client:
                with self.assertRaises(RateLimitError) as limited:
                    client.player_get("#ALWAYS")

        self.assertEqual(limited.exception.status, 429)
        self.assertEqual(limited.exception.retry_after, 0.0)
        attempts = [
            request
            for request in self.seen
            if request["path"] == "/v1/players/%23ALWAYS"
        ]
        self.assertEqual(len(attempts), 3)
        self.assertEqual(sleep.call_count, 2)

    def test_invalid_json_and_invalid_model_raise_validation_error(self) -> None:
        with self.cr_client(token="secret") as client:
            with self.assertRaises(ValidationError):
                client.player_get("#BROKEN")
            with self.assertRaises(ValidationError):
                client.player_get("#INVALID")

    def test_raw_json_when_no_model_is_requested(self) -> None:
        with self.cr_client(token="secret") as client:
            raw = client._get("/raw")

        self.assertEqual(raw, {"raw": True})
        self.assertEqual(self.seen[-1]["path"], "/v1/raw")

    def test_context_manager_closes_session(self) -> None:
        client = self.cr_client(token="secret")
        self.assertIsNone(client._session)
        with client:
            self.assertIsNotNone(client._session)
        self.assertIsNone(client._session)
        client.close()  # safe to call again

    def test_bs_and_coc_clients_use_same_transport(self) -> None:
        with self.bs_client(token="secret") as client:
            with self.assertRaises(NotFoundError):
                client.brawlers_list()

        with self.coc_client(token="secret") as client:
            with self.assertRaises(NotFoundError):
                client.gold_pass_current_season()


if __name__ == "__main__":
    unittest.main()
