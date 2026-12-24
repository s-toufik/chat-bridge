from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Agent:
    name: str
    description: str
    default_model: str

    @property
    def title(self) -> str:
        return self.name.replace("-", " ").title()
