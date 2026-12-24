from dataclasses import dataclass

NAME_PLACEHOLDER: str = "{name}"
CARD_PATH: str = "/.well-known/agent-card.json"
API2A_PATH: str = "/v1/api2a"


@dataclass(frozen=True, slots=True)
class AgentUrls:
    template: str
    names: tuple[str, ...]

    def __post_init__(self) -> None:
        if NAME_PLACEHOLDER not in self.template:
            raise ValueError(f"The agent URL needs {NAME_PLACEHOLDER}: {self.template}")
        if not self.names:
            raise ValueError("No agent is configured")
        if len(set(self.names)) != len(self.names):
            raise ValueError(f"An agent is listed twice: {', '.join(self.names)}")

    @classmethod
    def of(cls, template: str, names: str) -> AgentUrls:
        return cls(
            template.strip().rstrip("/"),
            tuple(name.strip() for name in names.split(",") if name.strip()),
        )

    def knows(self, name: str) -> bool:
        return name in self.names

    def card(self, name: str) -> str:
        return self._base(name) + CARD_PATH

    def api2a(self, name: str) -> str:
        return self._base(name) + API2A_PATH

    def _base(self, name: str) -> str:
        return self.template.replace(NAME_PLACEHOLDER, name)
