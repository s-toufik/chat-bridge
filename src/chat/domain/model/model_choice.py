from dataclasses import dataclass

from chat.domain.exception.invalid_turn import InvalidTurn

SEPARATOR: str = ":"


@dataclass(frozen=True, slots=True)
class ModelChoice:
    agent: str
    model: str | None = None

    def __post_init__(self) -> None:
        if not self.agent.strip():
            raise InvalidTurn("Pick an agent as the model")
        if self.model is not None and not self.model.strip():
            raise InvalidTurn("The model after the agent is empty")

    @classmethod
    def of(cls, model_id: str) -> ModelChoice:
        agent, separator, model = model_id.partition(SEPARATOR)
        return cls(agent, model if separator else None)

    @property
    def id(self) -> str:
        return self.agent if self.model is None else f"{self.agent}{SEPARATOR}{self.model}"
