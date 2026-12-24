import pytest

from chat.application.use_case.stream_reply import StreamReply
from chat.domain.exception.unknown_agent import UnknownAgent
from chat.domain.model.agent_event import AgentEvent
from chat.domain.model.bearer_token import BearerToken
from chat.domain.model.chat_turn import ChatTurn
from chat.domain.model.reply_part import ReplyPart
from tests.support.fakes import SUPERVISOR, ScriptedGateway, StaticDirectory

TOKEN = BearerToken("token")


async def test_streams_the_agent_reply_and_stops_at_complete() -> None:
    gateway = ScriptedGateway(
        AgentEvent.status("Thinking"),
        AgentEvent.token("Hi"),
        AgentEvent.complete(),
        AgentEvent.token("never"),
    )
    use_case = StreamReply(StaticDirectory(SUPERVISOR), gateway)

    parts = [
        part async for part in await use_case.handle(ChatTurn("supervisor", "hello", "c1"), TOKEN)
    ]

    assert parts == [ReplyPart.thinking("Thinking\n"), ReplyPart.said("Hi")]
    assert gateway.closed
    assert gateway.calls == [(SUPERVISOR, ChatTurn("supervisor", "hello", "c1"), TOKEN)]


async def test_an_unknown_agent_is_refused_before_any_call() -> None:
    gateway = ScriptedGateway()

    with pytest.raises(UnknownAgent):
        await StreamReply(StaticDirectory(SUPERVISOR), gateway).handle(
            ChatTurn("nobody", "hello", "c1"), TOKEN
        )

    assert gateway.calls == []
