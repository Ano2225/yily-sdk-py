import pytest

import yily
from yily._errors import YilyError, YilyErrorCode
from yily._utils import (
    build_url,
    normalize_base_url,
    normalize_variable_name,
)


@pytest.mark.parametrize(
    ("raw", "expected_code"),
    [
        ("", YilyErrorCode.MISSING_BASE_URL),
        ("example.com", YilyErrorCode.INVALID_BASE_URL),
        ("ftp://example.com", YilyErrorCode.INVALID_BASE_URL),
        ("https://", YilyErrorCode.INVALID_BASE_URL),
        ("https://user@example.com", YilyErrorCode.INVALID_BASE_URL),
        ("https://example.com/api?q=1", YilyErrorCode.INVALID_BASE_URL),
        ("https://example.com/api#x", YilyErrorCode.INVALID_BASE_URL),
        (" http://127.0.0.1", YilyErrorCode.INVALID_BASE_URL),
        ("http://example.com", YilyErrorCode.INVALID_BASE_URL),
    ],
)
def test_base_url_validation(raw: str, expected_code: YilyErrorCode) -> None:
    with pytest.raises(YilyError) as excinfo:
        normalize_base_url(raw)
    assert excinfo.value.code is expected_code


@pytest.mark.parametrize(
    "raw",
    [
        "https://example.com?",
        "https://example.com#",
        "https://user:password@example.com",
        "https://example.com:invalid",
    ],
)
def test_base_url_rejects_malformed_urls(raw: str) -> None:
    with pytest.raises(YilyError):
        normalize_base_url(raw)


def test_base_url_is_normalized_and_api_v1_is_added_once() -> None:
    assert (
        normalize_base_url(" HTTPS://EXAMPLE.COM ".strip())
        == "https://example.com/api/v1"
    )
    assert (
        normalize_base_url("https://example.com/root///")
        == "https://example.com/root/api/v1"
    )
    assert (
        normalize_base_url("https://example.com/api/v1/")
        == "https://example.com/api/v1"
    )


def test_loopback_http_requires_explicit_opt_in() -> None:
    assert (
        normalize_base_url("http://127.0.0.1:8080/root/", allow_insecure_http=True)
        == "http://127.0.0.1:8080/root/api/v1"
    )
    assert (
        normalize_base_url("http://localhost:8080", allow_insecure_http=True)
        == "http://localhost:8080/api/v1"
    )
    assert (
        normalize_base_url("http://[::1]:8080", allow_insecure_http=True)
        == "http://[::1]:8080/api/v1"
    )
    with pytest.raises(YilyError):
        normalize_base_url("http://127.0.0.1:8080")


def test_normalize_variable_name_trims_whitespace() -> None:
    assert normalize_variable_name("  database   password  ") == "DATABASE_PASSWORD"


@pytest.mark.parametrize("raw", ["", "a" * 256, "database/password", "database-é"])
def test_normalize_variable_name_rejects_invalid_names(raw: str) -> None:
    with pytest.raises(YilyError) as excinfo:
        normalize_variable_name(raw)
    assert excinfo.value.code is YilyErrorCode.INVALID_VARIABLE_NAME


def test_url_building_preserves_base_path_and_encodes_segments() -> None:
    assert (
        build_url("https://example.com/root/", "ENV123456789012", "database password")
        == "https://example.com/root/api/v1/ENV123456789012/database%20password"
    )


def test_build_url_does_not_duplicate_api_prefix() -> None:
    assert (
        build_url("https://example.com/api/v1/", "environments")
        == "https://example.com/api/v1/environments"
    )


@pytest.mark.parametrize("segment", [".", "..", "a/b", "a\\b", "", 42, None])
def test_url_building_rejects_unsafe_segments(segment: object) -> None:
    with pytest.raises(YilyError):
        build_url("https://example.com", segment)  # type: ignore[arg-type]


def test_public_utility_exports() -> None:
    assert yily.build_url is build_url
    assert yily.normalize_variable_name is normalize_variable_name
