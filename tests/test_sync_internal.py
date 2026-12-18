"""Unit tests for the synchronous-only internals."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from pydantic import TypeAdapter

from supercellkit._internal.http_sync import _BaseSupercellClient
from supercellkit._internal.retry import with_retry_sync
from supercellkit.models import SupercellModel


class SyncRetryTests(unittest.TestCase):
    def test_eventually_succeeds(self) -> None:
        calls = 0

        @with_retry_sync(on=(ValueError,), max_attempts=3, base_delay=0.001)
        def flaky() -> str:
            nonlocal calls
            calls += 1
            if calls < 3:
                raise ValueError("not yet")
            return "ok"

        with patch("supercellkit._internal.retry.time.sleep") as sleep:
            self.assertEqual(flaky(), "ok")
        self.assertEqual(calls, 3)
        self.assertEqual(sleep.call_count, 2)

    def test_raises_after_max_attempts(self) -> None:
        calls = 0

        @with_retry_sync(on=(ValueError,), max_attempts=2, base_delay=0.001)
        def always_fails() -> None:
            nonlocal calls
            calls += 1
            raise ValueError("nope")

        with patch("supercellkit._internal.retry.time.sleep"):
            with self.assertRaises(ValueError):
                always_fails()
        self.assertEqual(calls, 2)

    def test_uses_retry_after(self) -> None:
        class Limited(Exception):
            retry_after = 0.25

        @with_retry_sync(on=(Limited,), max_attempts=2, base_delay=10)
        def limited() -> str:
            raise Limited()

        with patch("supercellkit._internal.retry.time.sleep") as sleep:
            with self.assertRaises(Limited):
                limited()
        sleep.assert_called_once_with(0.25)

    def test_does_not_retry_other_exceptions(self) -> None:
        calls = 0

        @with_retry_sync(on=(ValueError,), max_attempts=3, base_delay=0.001)
        def raises_type_error() -> None:
            nonlocal calls
            calls += 1
            raise TypeError("boom")

        with self.assertRaises(TypeError):
            raises_type_error()
        self.assertEqual(calls, 1)


class SyncBaseClientTests(unittest.TestCase):
    def test_subclass_requires_base_url(self) -> None:
        with self.assertRaises(TypeError):

            class MissingBaseUrl(_BaseSupercellClient):
                pass

    def test_url_joining_and_session_lifecycle(self) -> None:
        class TestClient(_BaseSupercellClient):
            BASE_URL = "https://example.test/v1/"

        client = TestClient(token="secret", timeout=2.5)
        self.assertEqual(
            client._url("/players/%23ABC"),
            "https://example.test/v1/players/%23ABC",
        )
        self.assertEqual(
            client._url("players/%23ABC"),
            "https://example.test/v1/players/%23ABC",
        )
        self.assertEqual(client._headers, {"Authorization": "Bearer secret"})
        self.assertEqual(client.timeout, 2.5)

        session = client._get_session()
        self.assertIs(client._get_session(), session)
        client.close()
        self.assertIsNone(client._session)

    def test_parse_handles_models_adapters_and_raw_json(self) -> None:
        class TestClient(_BaseSupercellClient):
            BASE_URL = "https://example.test/v1"

        client = TestClient(token="secret")
        raw = b'{"tag": "#ABC", "name": "Player"}'

        self.assertEqual(client._parse(raw, None), {"tag": "#ABC", "name": "Player"})

        class Tagged(SupercellModel):
            tag: str
            name: str

        parsed = client._parse(raw, Tagged)
        self.assertIsInstance(parsed, Tagged)
        self.assertEqual(parsed.name, "Player")

        adapter = TypeAdapter(list[Tagged])
        parsed_list = client._parse(b'[{"tag": "#ABC", "name": "P"}]', adapter)
        self.assertEqual(len(parsed_list), 1)
        self.assertEqual(parsed_list[0].tag, "#ABC")


if __name__ == "__main__":
    unittest.main()
