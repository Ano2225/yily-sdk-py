"""URL and variable-name utilities for the Yily SDK."""

import ipaddress
import re
from typing import Final
from urllib.parse import quote, urlsplit, urlunsplit

from ._errors import YilyError, YilyErrorCode
from ._validation import validate_allow_insecure_http

VARIABLE_NAME_PATTERN = re.compile(r"[A-Z0-9_]{1,255}\Z")
API_VERSION_PATH: Final[str] = "/api/v1"


def normalize_base_url(base_url: str, *, allow_insecure_http: bool = False) -> str:
    """Validate and normalize a Yily base URL with the API version path."""
    allow_insecure_http = validate_allow_insecure_http(allow_insecure_http)
    if not isinstance(base_url, str) or not base_url:
        raise YilyError(YilyErrorCode.MISSING_BASE_URL, "yily: base URL is missing")
    if (
        base_url != base_url.strip()
        or any(char.isspace() for char in base_url)
        or base_url.endswith(("?", "#"))
    ):
        raise YilyError(YilyErrorCode.INVALID_BASE_URL, "yily: invalid base URL")

    try:
        parsed = urlsplit(base_url)
        port = parsed.port
    except (TypeError, ValueError):
        raise YilyError(
            YilyErrorCode.INVALID_BASE_URL, "yily: invalid base URL"
        ) from None

    if parsed.scheme not in ("https", "http"):
        raise YilyError(YilyErrorCode.INVALID_BASE_URL, "yily: invalid base URL")
    if (
        not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
    ):
        raise YilyError(YilyErrorCode.INVALID_BASE_URL, "yily: invalid base URL")
    if parsed.query or parsed.fragment:
        raise YilyError(YilyErrorCode.INVALID_BASE_URL, "yily: invalid base URL")

    if parsed.scheme == "http":
        if not allow_insecure_http:
            raise YilyError(YilyErrorCode.INVALID_BASE_URL, "yily: invalid base URL")
        if parsed.hostname.lower() != "localhost":
            try:
                address = ipaddress.ip_address(parsed.hostname)
            except ValueError:
                raise YilyError(
                    YilyErrorCode.INVALID_BASE_URL, "yily: invalid base URL"
                ) from None
            if not address.is_loopback:
                raise YilyError(
                    YilyErrorCode.INVALID_BASE_URL, "yily: invalid base URL"
                )

    path = parsed.path.rstrip("/")
    if not path.endswith(API_VERSION_PATH):
        path = f"{path}{API_VERSION_PATH}" if path else API_VERSION_PATH
    host = parsed.hostname
    if parsed.netloc.startswith("[") or ":" in host:
        host = f"[{host}]"
    if port is not None:
        host = f"{host}:{port}"

    return urlunsplit((parsed.scheme.lower(), host.lower(), path, "", ""))


def normalize_variable_name(variable_name: str) -> str:
    """Apply Yily's variable-name normalization and validation."""
    if not isinstance(variable_name, str) or not variable_name:
        raise YilyError(
            YilyErrorCode.INVALID_VARIABLE_NAME,
            "yily: invalid variable name",
        )

    normalized = re.sub(r"\s+", "_", variable_name.strip().upper())
    if VARIABLE_NAME_PATTERN.fullmatch(normalized) is None:
        raise YilyError(
            YilyErrorCode.INVALID_VARIABLE_NAME,
            "yily: invalid variable name",
        )
    return normalized


def build_url(
    base_url: str,
    *segments: str,
    allow_insecure_http: bool = False,
) -> str:
    """Append URL path segments to a normalized base URL safely."""
    allow_insecure_http = validate_allow_insecure_http(allow_insecure_http)
    normalized_base = normalize_base_url(
        base_url,
        allow_insecure_http=allow_insecure_http,
    )
    parsed = urlsplit(normalized_base)

    if any(
        not isinstance(segment, str)
        or not segment
        or segment in (".", "..")
        or "/" in segment
        or "\\" in segment
        for segment in segments
    ):
        raise YilyError(YilyErrorCode.INVALID_BASE_URL, "yily: invalid URL segment")

    encoded = [quote(segment, safe="") for segment in segments]
    path = parsed.path.rstrip("/")
    if encoded:
        path = f"{path}/{'/'.join(encoded)}" if path else f"/{'/'.join(encoded)}"
    return urlunsplit((parsed.scheme, parsed.netloc, path, "", ""))
