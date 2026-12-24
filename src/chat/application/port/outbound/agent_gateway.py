from collections.abc import AsyncGenerator
from typing import Protocol, runtime_checkable

from chat.domain.model.agent import Agent
from chat.domain.model.agent_event import AgentEvent
from chat.domain.model.bearer_token import BearerToken
from chat.domain.model.chat_turn import ChatTurn


@runtime_checkable
class AgentGateway(Protocol):
    async def open(
        self, agent: Agent, model: str, turn: ChatTurn, token: BearerToken
    ) -> AsyncGenerator[AgentEvent]: ...
