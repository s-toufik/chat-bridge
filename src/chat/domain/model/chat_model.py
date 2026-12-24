from dataclasses import dataclass

from chat.domain.model.agent import Agent
from chat.domain.model.model_choice import ModelChoice

TITLE_SEPARATOR: str = " · "


@dataclass(frozen=True, slots=True)
class ChatModel:
    agent: Agent
    model: str | None = None

    @property
    def choice(self) -> ModelChoice:
        return ModelChoice(self.agent.name, self.model)

    @property
    def id(self) -> str:
        return self.choice.id

    @property
    def title(self) -> str:
        if self.model is None:
            return self.agent.title
        return f"{self.agent.title}{TITLE_SEPARATOR}{self.model.rsplit('/', 1)[-1]}"

    @property
    def description(self) -> str:
        return self.agent.description
