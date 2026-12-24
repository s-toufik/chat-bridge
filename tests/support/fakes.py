from collections.abc import AsyncGenerator

from chat.domain.exception.unknown_agent import UnknownAgent
from chat.domain.model.agent import Agent
from chat.domain.model.agent_event import AgentEvent
from chat.domain.model.bearer_token import BearerToken
from chat.domain.model.chat_turn import ChatTurn

SUPERVISOR = Agent("supervisor", "Answers and hands work to the specialists", "qwen3-8b")


class StaticDirectory:
    def __init__(self, *agents: Agent) -> None:
        self._agents = {agent.name: agent for agent in agents}

    async def agents(self) -> tuple[Agent, ...]:
        return tuple(self._agents.values())

    async def agent(self, name: str) -> Agent:
        if name not in self._agents:
            raise UnknownAgent(f"No agent is named '{name}'")
        return self._agents[name]


class ScriptedGateway:
    def __init__(self, *events: AgentEvent) -> None:
        self._events = events
        self.calls: list[tuple[Agent, ChatTurn, BearerToken]] = []
        self.closed = False

    async def open(
        self, agent: Agent, turn: ChatTurn, token: BearerToken
    ) -> AsyncGenerator[AgentEvent]:
        self.calls.append((agent, turn, token))
        return self._stream()

    async def _stream(self) -> AsyncGenerator[AgentEvent]:
        try:
            for event in self._events:
                yield event
        finally:
            self.closed = True
