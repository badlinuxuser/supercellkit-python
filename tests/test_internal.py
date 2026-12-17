"""Unit tests for the internal helpers."""

from __future__ import annotations

import asyncio
import unittest

from supercellkit._internal import errors
from supercellkit._internal.params import _PaginationParams, _build_params
from supercellkit._internal.retry import with_retry_async
from supercellkit._internal.tags import normalize_tag


class TagTests(unittest.TestCase):
    def test_accepts_supported_formats(self) -> None:
        self.assertEqual(normalize_tag("#pylq2r"), "%23PYLQ2R")
        self.assertEqual(normalize_tag("PYLQ2R"), "%23PYLQ2R")
        self.assertEqual(normalize_tag("%23pylq2r"), "%23PYLQ2R")
        self.assertEqual(normalize_tag("  #PylQ2R  "), "%23PYLQ2R")

    def test_rejects_invalid_values(self) -> None:
        with self.assertRaises(TypeError):
            normalize_tag(123)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            normalize_tag("")
        with self.assertRaises(ValueError):
            normalize_tag("#")
        with self.assertRaises(ValueError):
            normalize_tag("#BAD-TAG")


class ParameterTests(unittest.TestCase):
    def test_build_params_converts_camel_case_and_skips_none(self) -> None:
        params = _build_params(
            {
                "self": object(),
                "name": "clan",
                "min_members": 5,
                "max_members": None,
                "location_id": 42,
            }
        )
        self.assertEqual(
            params,
            {"name": "clan", "minMembers": 5, "locationId": 42},
        )

    def test_build_params_excludes_path_parameters(self) -> None:
        params = _build_params(
            {"clan_tag": "abc", "min_members": 5},
            exclude={"clan_tag"},
        )
        self.assertEqual(params, {"minMembers": 5})

    def test_build_params_expands_pagination(self) -> None:
        params = _build_params(
            {
                "name": "clan",
                "pagination": _PaginationParams(
                    limit=10,
                    after="cursor",
                ),
            }
        )
        self.assertEqual(
            params,
            {"name": "clan", "limit": 10, "after": "cursor"},
        )

    def test_pagination_validates_values(self) -> None:
        with self.assertRaises(ValueError):
            _build_params({"pagination": _PaginationParams(limit=0)})
        with self.assertRaises(ValueError):
            _build_params({"pagination": _PaginationParams(limit=-1)})
        with self.assertRaises(ValueError):
            _build_params(
                {"pagination": _PaginationParams(after="a", before="b")}
            )

    def test_pagination_omits_empty_cursors(self) -> None:
        self.assertEqual(
            _build_params(
                {
                    "pagination": _PaginationParams(
                        limit=None,  # type: ignore[typeddict-item]
                        after="",
                        before="",
                    )
                }
            ),
            {},
        )
        self.assertEqual(
            _build_params(
                {"pagination": _PaginationParams(before="prev")}
            ),
            {"before": "prev"},
        )

    def test_build_params_rejects_foreign_pagination_object(self) -> None:
        with self.assertRaises(TypeError):
            _build_params({"pagination": object()})

    def test_build_params_rejects_unknown_pagination_keys(self) -> None:
        with self.assertRaises(ValueError):
            _build_params({"pagination": {"page": 1}})


class ErrorTests(unittest.TestCase):
    def test_base_error_fields_and_message(self) -> None:
        exc = errors.SupercellAPIError(400, "badRequest", "Bad parameters")
        self.assertEqual(exc.status, 400)
        self.assertEqual(exc.reason, "badRequest")
        self.assertEqual(exc.message, "Bad parameters")
        self.assertIn("[400] badRequest: Bad parameters", str(exc))

    def test_not_found_fallback_message_and_path(self) -> None:
        exc = errors.NotFoundError("/players/%23ABC")
        self.assertEqual(exc.path, "/players/%23ABC")
        self.assertEqual(exc.status, 404)
        self.assertIn("/players/%23ABC", str(exc))

    def test_retry_after_parsing(self) -> None:
        self.assertEqual(
            errors.RateLimitError(429, retry_after="12.5").retry_after,
            12.5,
        )
        self.assertEqual(
            errors.RateLimitError(429, retry_after="0").retry_after,
            0.0,
        )
        self.assertIsNone(
            errors.RateLimitError(429, retry_after="not-a-date").retry_after,
        )
        self.assertIsNone(
            errors.RateLimitError(429, retry_after=None).retry_after,
        )

    def test_retryable_and_status_mapping(self) -> None:
        self.assertIn(errors.RateLimitError, errors.RETRYABLE)
        self.assertIn(errors.ServerError, errors.RETRYABLE)
        self.assertIn(errors.MaintenanceError, errors.RETRYABLE)
        self.assertIs(errors._ERRORS[400], errors.BadRequestError)
        self.assertIs(errors._ERRORS[401], errors.AuthError)
        self.assertIs(errors._ERRORS[403], errors.AuthError)
        self.assertIs(errors._ERRORS[500], errors.ServerError)
        self.assertIs(errors._ERRORS[503], errors.MaintenanceError)


class RetryTests(unittest.IsolatedAsyncioTestCase):
    async def test_eventually_succeeds(self) -> None:
        calls = 0

        @with_retry_async(on=(ValueError,), max_attempts=3, base_delay=0.001)
        async def flaky() -> str:
            nonlocal calls
            calls += 1
            if calls < 3:
                raise ValueError("not yet")
            return "ok"

        self.assertEqual(await flaky(), "ok")
        self.assertEqual(calls, 3)

    async def test_raises_after_max_attempts(self) -> None:
        calls = 0

        @with_retry_async(on=(ValueError,), max_attempts=2, base_delay=0.001)
        async def always_fails() -> None:
            nonlocal calls
            calls += 1
            raise ValueError("boom")

        with self.assertRaises(ValueError):
            await always_fails()
        self.assertEqual(calls, 2)

    async def test_uses_retry_after_header(self) -> None:
        calls = 0

        @with_retry_async(
            on=(errors.RateLimitError,),
            max_attempts=2,
            base_delay=10,
        )
        async def limited() -> str:
            nonlocal calls
            calls += 1
            if calls == 1:
                raise errors.RateLimitError(429, retry_after="0")
            return "ok"

        started = asyncio.get_running_loop().time()
        self.assertEqual(await limited(), "ok")
        elapsed = asyncio.get_running_loop().time() - started
        self.assertLess(elapsed, 1.0)
        self.assertEqual(calls, 2)

    async def test_does_not_retry_other_exceptions(self) -> None:
        calls = 0

        @with_retry_async(on=(ValueError,), max_attempts=3, base_delay=0.001)
        async def raises_type_error() -> None:
            nonlocal calls
            calls += 1
            raise TypeError("not retryable")

        with self.assertRaises(TypeError):
            await raises_type_error()
        self.assertEqual(calls, 1)


if __name__ == "__main__":
    unittest.main()
