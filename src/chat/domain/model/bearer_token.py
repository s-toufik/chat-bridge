from dataclasses import dataclass, field

from chat.domain.exception.missing_credentials import MissingCredentials

SCHEME: str = "bearer"


@dataclass(frozen=True, slots=True)
class BearerToken:
    value: str = field(repr=False)

    def __post_init__(self) -> None:
        if not self.value.strip():
            raise MissingCredentials("A bearer token is required")

    @classmethod
    def from_authorization(cls, header: str | None) -> BearerToken:
        scheme, _, value = (header or "").strip().partition(" ")
        if scheme.lower() != SCHEME:
            raise MissingCredentials("A bearer token is required")
        return cls(value.strip())

    @property
    def authorization(self) -> str:
        return f"Bearer {self.value}"
