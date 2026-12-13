"""Central Yily SDK configuration."""

from dataclasses import dataclass, field

from ._utils import normalize_base_url
from ._validation import (
    HTTPTransport,
    validate_allow_insecure_http,
    validate_environment_id,
    validate_timeout,
    validate_token,
    validate_transport,
)


@dataclass(frozen=True, slots=True, kw_only=True)
class Config:
    """Immutable Yily client configuration."""

    base_url: str = ""
    environment_id: str = ""
    token: str = field(default="", repr=False)
    timeout: float = 5.0
    allow_insecure_http: bool = False
    transport: HTTPTransport | None = None

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "allow_insecure_http",
            validate_allow_insecure_http(self.allow_insecure_http),
        )
        object.__setattr__(
            self,
            "base_url",
            normalize_base_url(
                self.base_url,
                allow_insecure_http=self.allow_insecure_http,
            ),
        )
        object.__setattr__(
            self, "environment_id", validate_environment_id(self.environment_id)
        )
        object.__setattr__(self, "token", validate_token(self.token))
        object.__setattr__(self, "timeout", validate_timeout(self.timeout))
        object.__setattr__(self, "transport", validate_transport(self.transport))
