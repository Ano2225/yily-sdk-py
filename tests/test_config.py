import dataclasses

import pytest

import yily
from yily._config import Config

VALID_TOKEN = "yily_" + "A" * 32
VALID_ENVIRONMENT_ID = "ENV123456789012"


def valid_config(**overrides: object) -> Config:
    values: dict[str, object] = {
        "base_url": "https://example.com",
        "environment_id": VALID_ENVIRONMENT_ID,
        "token": VALID_TOKEN,
    }
    values.update(overrides)
    return Config(**values)  # type: ignore[arg-type]


def test_config_is_frozen_and_replace_is_supported() -> None:
    config = valid_config()
    with pytest.raises(dataclasses.FrozenInstanceError):
        config.timeout = 10.0  # type: ignore[misc]

    replaced = dataclasses.replace(config, timeout=10)
    assert replaced.timeout == 10.0


def test_token_is_hidden_from_repr() -> None:
    config = valid_config()
    assert VALID_TOKEN not in repr(config)


def test_public_exports() -> None:
    assert yily.Config is Config
