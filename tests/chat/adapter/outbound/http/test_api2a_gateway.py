import json

import httpx
import pytest

from chat.adapter.outbound.http.agent_urls import AgentUrls
from chat.adapter.outbound.http.api2a_gateway import Api2aGateway
from chat.domain.exception.agent_refused import AgentRefused
from chat.domain.exception.agent_unavailable import AgentUnavailable
from chat.domain.model.agent_event import AgentEvent, AgentEventKind
from chat.domain.model.bearer_token import BearerToken
from chat.domain.model.chat_turn import ChatTurn
from chat.domain.model.model_choice import ModelChoice
from tests.support.fakes import SUPERVISOR

URLS = AgentUrls.of("http://agent-{name}/api/agents/{name}", "supervisor")
TURN = ChatTurn(ModelChoice("supervisor"), "how are the pods?", "chat-1")
MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"
TOKEN = BearerToken("abc")


def frame(event: str, content: str) -> str:
    return f"event: {event}\ndata: {json.dumps({'type': event, 'content': content})}\n\n"


def gateway(handler) -> Api2aGateway:
    return Api2aGateway(httpx.AsyncClient(transport=httpx.MockTransport(handler)), URLS)


async def test_posts_the_turn_with_the_token_and_decodes_the_stream() -> None:
    seen: list[httpx.Request] = []
    progress = json.dumps({"kind": "tool", "path": [], "name": "kube_pods", "state": "done"})
    body = (
        ": heartbeat\n\n"
        + frame("status", "Planning")
        + frame("progress", progress)
        + frame("token", "All ")
        + "event: final\ndata: "
        + json.dumps({"session_id": "chat-1", "content": "All fine", "metadata": {}})
        + "\n\n"
        + frame("mystery", "x")
        + frame("complete", "")
    )

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, text=body, headers={"content-type": "text/event-stream"})

    events = [event async for event in await gateway(handler).open(SUPERVISOR, MODEL, TURN, TOKEN)]

    assert [event.kind for event in events] == [
        AgentEventKind.STATUS,
        AgentEventKind.PROGRESS,
        AgentEventKind.TOKEN,
        AgentEventKind.FINAL,
        AgentEventKind.COMPLETE,
    ]
    assert events[1].progress is not None and events[1].progress.line() == "kube_pods answered"
    assert events[3] == AgentEvent.final("All fine")
    request = seen[0]
    assert str(request.url) == "http://agent-supervisor/api/agents/supervisor/v1/api2a"
    assert request.headers["authorization"] == "Bearer abc"
    assert json.loads(request.content) == {
        "message": "how are the pods?",
        "model_name": MODEL,
        "request_id": "chat-1",
        "auto_approve": False,
    }


@pytest.mark.parametrize("status", [401, 403])
async def test_a_refusal_keeps_its_status(status: int) -> None:
    with pytest.raises(AgentRefused) as refused:
        await gateway(lambda _r: httpx.Response(status, json={"detail": "no role"})).open(
            SUPERVISOR, MODEL, TURN, TOKEN
        )

    assert refused.value.status == status
    assert str(refused.value) == "no role"


async def test_an_agent_at_capacity_or_down_is_unavailable() -> None:
    with pytest.raises(AgentUnavailable):
        await gateway(lambda _r: httpx.Response(503, text="busy")).open(
            SUPERVISOR, MODEL, TURN, TOKEN
        )

    def broken(_request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused")

    with pytest.raises(AgentUnavailable):
        await gateway(broken).open(SUPERVISOR, MODEL, TURN, TOKEN)
