from dataclasses import dataclass

from chat.domain.model.agent import Agent
from chat.domain.model.chat_model import ChatModel


@dataclass(frozen=True, slots=True)
class ModelMenu:
    shown: tuple[str, ...] = ()

    def entries(self, agents: tuple[Agent, ...]) -> tuple[ChatModel, ...]:
        return tuple(entry for agent in agents for entry in self._entries_of(agent))

    def _entries_of(self, agent: Agent) -> tuple[ChatModel, ...]:
        picks = tuple(ChatModel(agent, model) for model in self.shown if agent.accepts(model))
        return (ChatModel(agent), *picks)
