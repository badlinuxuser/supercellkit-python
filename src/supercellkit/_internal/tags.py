"""Helpers for normalising Supercell player, club and card tags."""

import re

__all__ = ["normalize_tag"]

_TAG_RE = re.compile(r"^[0-9A-Z]+$")


def normalize_tag(tag: str) -> str:
    """Convert a tag into its URL-safe representation.

    Supercell tags are case-insensitive alphanumeric strings that start with
    ``#`` and must be sent URL-encoded as ``%23`` in request paths. Surrounding
    whitespace and a leading ``#``/``%23`` are accepted, so ``"#PYLQ2R"``,
    ``"pylq2r"`` and ``"%23PYLQ2R"`` all become ``"%23PYLQ2R"``.

    Args:
        tag: Tag as written by the user, with or without a leading ``#``.

    Returns:
        The normalised tag ready to be embedded in a request path.

    Raises:
        TypeError: If ``tag`` is not a string.
        ValueError: If the tag is empty or contains characters outside
            ``A-Z``/``0-9``.
    """

    if not isinstance(tag, str):
        raise TypeError("tag must be a string")

    value = tag.strip().upper()
    if value.startswith("%23"):
        value = value[3:]
    elif value.startswith("#"):
        value = value[1:]

    if not value:
        raise ValueError("tag must not be empty")
    if not _TAG_RE.fullmatch(value):
        raise ValueError(
            f"invalid tag {tag!r}: expected uppercase letters and digits "
            "after the leading '#'"
        )

    return "%23" + value


#: Backwards-compatible private alias used by older code.
_tags = normalize_tag
