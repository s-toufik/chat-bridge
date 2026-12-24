import pytest

from chat.application.use_case.stream_reply import StreamReply
from chat.domain.exception.unknown_agent import UnknownAgent
from chat.domain.exception.unknown_model import UnknownModel
from chat.domain.model.agent_event import AgentEvent
from chat.domain.model.bearer_token import BearerToken
from chat.domain.model.chat_turn import ChatTurn
from chat.domain.model.model_choice import ModelChoice
from chat.domain.model.reply_part import ReplyPart
from tests.support.fakes import SUPERVISOR, ScriptedGateway, StaticDirectory

TOKEN = BearerToken("token")
LIGHTNING = "nvidia/nemotron-3.5-lightning-30b-a3b"


async def test_streams_the_agent_reply_and_stops_at_complete() -> None:
    gateway = ScriptedGateway(
        AgentEvent.status("Thinking"),
        AgentEvent.token("Hi"),
        AgentEvent.complete(),
        AgentEvent.token("never"),
    )
    use_case = StreamReply(StaticDirectory(SUPERVISOR), gateway, None)

    parts = [
        part
        async for part in await use_case.handle(
            ChatTurn(ModelChoice("supervisor"), "hello", "c1"), TOKEN
        )
    ]

    assert parts == [ReplyPart.thinking("Thinking\n"), ReplyPart.said("Hi")]
    assert gateway.closed
    assert gateway.calls == [
        (SUPERVISOR, "qwen3-8b", ChatTurn(ModelChoice("supervisor"), "hello", "c1"), TOKEN)
    ]


async def test_an_unknown_agent_is_refused_before_any_call() -> None:
    gateway = ScriptedGateway()

    with pytest.raises(UnknownAgent):
        await StreamReply(StaticDirectory(SUPERVISOR), gateway, None).handle(
            ChatTurn(ModelChoice("nobody"), "hello", "c1"), TOKEN
        )

    assert gateway.calls == []


@pytest.mark.parametrize(
    ("choice", "preferred", "model"),
    [
        (ModelChoice("supervisor", LIGHTNING), None, LIGHTNING),
        (ModelChoice("supervisor"), LIGHTNING, LIGHTNING),
        (ModelChoice("supervisor"), "not-offered", "qwen3-8b"),
    ],
)
async def test_asks_the_agent_for_the_chosen_then_the_preferred_model(
    choice: ModelChoice, preferred: str | None, model: str
) -> None:
    gateway = ScriptedGateway(AgentEvent.complete())

    await StreamReply(StaticDirectory(SUPERVISOR), gateway, preferred).handle(
        ChatTurn(choice, "hello", "c1"), TOKEN
    )

    assert gateway.calls[0][1] == model


async def test_a_model_the_agent_lacks_is_refused_before_any_call() -> None:
    gateway = ScriptedGateway()

    with pytest.raises(UnknownModel):
        await StreamReply(StaticDirectory(SUPERVISOR), gateway, None).handle(
            ChatTurn(ModelChoice("supervisor", "elsewhere"), "hello", "c1"), TOKEN
        )

    assert gateway.calls == []
