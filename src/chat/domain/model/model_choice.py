from dataclasses import dataclass

from chat.domain.exception.invalid_turn import InvalidTurn
from chat.domain.model.thinking import Thinking


@dataclass(frozen=True, slots=True)
class ModelChoice:
    agent: str
    model: str | None = None
    thinking: Thinking | None = None

    def __post_init__(self) -> None:
        if not self.agent.strip():
            raise InvalidTurn("Pick an agent as the model")
        if self.model is not None and not self.model.strip():
            raise InvalidTurn("The agent's model is empty")
