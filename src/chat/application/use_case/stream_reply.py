from collections.abc import AsyncGenerator
from contextlib import aclosing

from chat.application.port.outbound.agent_directory import AgentDirectory
from chat.application.port.outbound.agent_gateway import AgentGateway
from chat.domain.model.agent import Agent
from chat.domain.model.agent_event import AgentEvent
from chat.domain.model.bearer_token import BearerToken
from chat.domain.model.chat_turn import ChatTurn
from chat.domain.model.reply import Reply
from chat.domain.model.reply_part import ReplyPart


class StreamReply:
    def __init__(
        self, directory: AgentDirectory, gateway: AgentGateway, preferred_model: str | None
    ) -> None:
        self._directory = directory
        self._gateway = gateway
        self._preferred_model = preferred_model

    async def handle(self, turn: ChatTurn, token: BearerToken) -> AsyncGenerator[ReplyPart]:
        agent: Agent = await self._directory.agent(turn.choice.agent)
        model = agent.model_for(turn.choice.model, self._preferred_model)
        events: AsyncGenerator[AgentEvent] = await self._gateway.open(agent, model, turn, token)
        return _parts(events)


async def _parts(events: AsyncGenerator[AgentEvent]) -> AsyncGenerator[ReplyPart]:
    reply = Reply()
    async with aclosing(events) as stream:
        async for event in stream:
            for part in reply.take(event):
                yield part
            if reply.ended:
                return
