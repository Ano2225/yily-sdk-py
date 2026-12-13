"""Validation helpers for Yily SDK configuration values."""

import math
import re
from typing import Protocol, cast

from ._errors import YilyError, YilyErrorCode

_ENVIRONMENT_ID_PATTERN = re.compile(r"ENV[A-Za-z0-9]{12}\Z")
_TOKEN_PATTERN = re.compile(r"yily_[A-Za-z0-9_-]{32}\Z")


class HTTPTransport(Protocol):
    """Minimal custom transport marker used until issue #9 defines the full API."""

    def send(self, *args: object, **kwargs: object) -> object: ...


def validate_environment_id(environment_id: str) -> str:
    """Validate and normalize an environment identifier."""
    if not isinstance(environment_id, str) or not environment_id:
        raise YilyError(
            YilyErrorCode.MISSING_ENVIRONMENT_ID,
            "yily: environment ID is missing",
        )
    normalized = environment_id.strip()
    if (
        normalized != environment_id
        or _ENVIRONMENT_ID_PATTERN.fullmatch(normalized) is None
    ):
        raise YilyError(
            YilyErrorCode.INVALID_ENVIRONMENT_ID,
            "yily: invalid environment ID",
        )
    return normalized


def validate_token(token: str) -> str:
    """Validate a PAT and keep its value out of SDK error messages."""
    if not isinstance(token, str) or not token:
        raise YilyError(YilyErrorCode.MISSING_TOKEN, "yily: token is missing")
    if token != token.strip() or _TOKEN_PATTERN.fullmatch(token) is None:
        raise YilyError(YilyErrorCode.INVALID_TOKEN, "yily: invalid token")
    return token


def validate_timeout(timeout: object) -> float:
    """Validate a finite, strictly positive timeout and return seconds as float."""
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
        raise YilyError(YilyErrorCode.INVALID_TIMEOUT, "yily: invalid timeout")
    try:
        normalized = float(timeout)
    except (OverflowError, ValueError):
        raise YilyError(
            YilyErrorCode.INVALID_TIMEOUT, "yily: invalid timeout"
        ) from None
    if not math.isfinite(normalized) or normalized <= 0:
        raise YilyError(YilyErrorCode.INVALID_TIMEOUT, "yily: invalid timeout")
    return normalized


def validate_allow_insecure_http(value: object) -> bool:
    """Require an explicit boolean for the local HTTP opt-in."""
    if not isinstance(value, bool):
        raise YilyError(YilyErrorCode.INVALID_BASE_URL, "yily: invalid base URL")
    return value


def validate_transport(transport: object) -> HTTPTransport | None:
    """Accept no transport or an object exposing a callable send method."""
    if transport is None:
        return None
    if not callable(getattr(transport, "send", None)):
        raise YilyError(
            YilyErrorCode.INVALID_TRANSPORT,
            "yily: invalid transport",
        )
    return cast(HTTPTransport, transport)
