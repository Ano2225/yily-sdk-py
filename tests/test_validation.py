import pytest

from yily._config import Config
from yily._errors import YilyError, YilyErrorCode
from yily._validation import (
    validate_allow_insecure_http,
    validate_environment_id,
    validate_timeout,
    validate_token,
    validate_transport,
)

VALID_TOKEN = "yily_" + "A" * 32
VALID_ENVIRONMENT_ID = "ENV123456789012"


@pytest.mark.parametrize(
    ("raw", "expected_code"),
    [
        ("", YilyErrorCode.MISSING_ENVIRONMENT_ID),
        ("env123456789012", YilyErrorCode.INVALID_ENVIRONMENT_ID),
        ("ENV12345678901", YilyErrorCode.INVALID_ENVIRONMENT_ID),
        ("ENV1234567890123", YilyErrorCode.INVALID_ENVIRONMENT_ID),
        (" ENV123456789012", YilyErrorCode.INVALID_ENVIRONMENT_ID),
    ],
)
def test_environment_id_validation(raw: str, expected_code: YilyErrorCode) -> None:
    with pytest.raises(YilyError) as excinfo:
        validate_environment_id(raw)
    assert excinfo.value.code is expected_code


@pytest.mark.parametrize(
    ("raw", "expected_code"),
    [
        ("", YilyErrorCode.MISSING_TOKEN),
        ("yily_" + "A" * 31, YilyErrorCode.INVALID_TOKEN),
        ("yily_" + "A" * 33, YilyErrorCode.INVALID_TOKEN),
        (" yily_" + "A" * 32, YilyErrorCode.INVALID_TOKEN),
    ],
)
def test_token_validation(raw: str, expected_code: YilyErrorCode) -> None:
    with pytest.raises(YilyError) as excinfo:
        validate_token(raw)
    assert excinfo.value.code is expected_code


@pytest.mark.parametrize(
    "timeout",
    [0, -1, -0.1, True, None, float("nan"), float("inf"), "5", 10**5000],
    ids=[
        "zero",
        "negative",
        "negative-float",
        "bool",
        "none",
        "nan",
        "infinity",
        "string",
        "huge-integer",
    ],
)
def test_timeout_rejects_invalid_values(timeout: object) -> None:
    with pytest.raises(YilyError) as excinfo:
        validate_timeout(timeout)
    assert excinfo.value.code is YilyErrorCode.INVALID_TIMEOUT


@pytest.mark.parametrize("timeout", [1, 2.5, 0.25])
def test_timeout_is_normalized_to_float(timeout: float) -> None:
    assert validate_timeout(timeout) == float(timeout)


@pytest.mark.parametrize("value", [None, 1, "true", "1"])
def test_allow_insecure_http_requires_boolean(value: object) -> None:
    with pytest.raises(YilyError) as excinfo:
        validate_allow_insecure_http(value)
    assert excinfo.value.code is YilyErrorCode.INVALID_BASE_URL


class ValidTransport:
    def send(self, *args: object, **kwargs: object) -> object:
        return object()


class InvalidTransport:
    pass


def test_transport_validation() -> None:
    transport = ValidTransport()
    assert validate_transport(transport) is transport
    with pytest.raises(YilyError) as excinfo:
        validate_transport(InvalidTransport())
    assert excinfo.value.code is YilyErrorCode.INVALID_TRANSPORT


def test_config_uses_validation_modules() -> None:
    config = Config(
        base_url="https://example.com",
        environment_id=VALID_ENVIRONMENT_ID,
        token=VALID_TOKEN,
    )
    assert config.timeout == 5.0
