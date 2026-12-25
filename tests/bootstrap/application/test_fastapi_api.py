import json
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi.testclient import TestClient
from pycraftcore.web.actuator import Actuator
from pycraftcore.web.schema import ApiSettings

from bootstrap.application.fastapi.fastapi_api import create_fastapi_api
from chat.application.use_case.list_agents import ListAgents
from chat.application.use_case.stream_reply import StreamReply
from chat.domain.exception.agent_refused import AgentRefused
from chat.domain.model.agent_event import AgentEvent
from chat.domain.model.bearer_token import BearerToken
from chat.domain.model.chat_turn import ChatTurn
from chat.domain.model.model_choice import ModelChoice
from chat.domain.model.thinking import Thinking
from tests.support.fakes import SUPERVISOR, ScriptedGateway, StaticDirectory

AUTH = {"Authorization": "Bearer abc", "X-OpenWebUI-Chat-Id": "chat-1"}
LIGHTNING = "nvidia/nemotron-3.5-lightning-30b-a3b"


class QuietLogger:
    def __getattr__(self, _name: str):
        return lambda *_args, **_kwargs: None


@asynccontextmanager
async def nothing() -> AsyncIterator[None]:
    yield


class RefusingGateway:
    async def open(self, _agent, _turn: ChatTurn, _token: BearerToken):
        raise AgentRefused(403, "no role agent:supervisor")


def client(gateway) -> TestClient:
    directory = StaticDirectory(SUPERVISOR)
    app = create_fastapi_api(
        ApiSettings(title="chat-bridge"),
        lifespan=nothing,
        list_agents=lambda: ListAgents(directory),
        stream_reply=lambda: StreamReply(directory, gateway),
        actuator=Actuator("chat-bridge", "1.0.0", "test", "N/A", lambda: True),
        logger=QuietLogger(),  # ty: ignore[invalid-argument-type]
    )
    return TestClient(app)


def ask(stream: bool, **overrides) -> dict:
    return {
        "model": "supervisor",
        "stream": stream,
        "messages": [
            {"role": "system", "content": "be brief"},
            {"role": "user", "content": "first"},
            {"role": "assistant", "content": "ok"},
            {"role": "user", "content": [{"type": "text", "text": "how are the pods?"}]},
        ],
    } | overrides


def test_lists_the_agents_as_models() -> None:
    response = client(ScriptedGateway()).get("/v1/models")

    assert response.json() == {
        "object": "list",
        "data": [
            {
                "id": "supervisor",
                "object": "model",
                "created": 0,
                "owned_by": "homelab",
                "name": "Supervisor",
                "description": SUPERVISOR.description,
            }
        ],
    }


def test_a_picked_model_reaches_the_agent() -> None:
    gateway = ScriptedGateway(AgentEvent.final("Fine"), AgentEvent.complete())

    client(gateway).post(
        "/v1/chat/completions", json=ask(False, agent_model=LIGHTNING), headers=AUTH
    )

    _, turn, _ = gateway.calls[0]
    assert turn.choice == ModelChoice("supervisor", LIGHTNING)


def test_a_picked_thinking_level_reaches_the_agent() -> None:
    gateway = ScriptedGateway(AgentEvent.final("Fine"), AgentEvent.complete())

    client(gateway).post(
        "/v1/chat/completions", json=ask(False, agent_thinking="high"), headers=AUTH
    )

    _, turn, _ = gateway.calls[0]
    assert turn.choice == ModelChoice("supervisor", None, Thinking.HIGH)


def test_auto_approve_reaches_the_agent() -> None:
    gateway = ScriptedGateway(AgentEvent.final("Fine"), AgentEvent.complete())

    client(gateway).post(
        "/v1/chat/completions", json=ask(False, agent_auto_approve=True), headers=AUTH
    )

    _, turn, _ = gateway.calls[0]
    assert turn.auto_approve is True


def test_an_unknown_thinking_level_is_refused() -> None:
    gateway = ScriptedGateway(AgentEvent.complete())

    response = client(gateway).post(
        "/v1/chat/completions", json=ask(False, agent_thinking="max"), headers=AUTH
    )

    assert response.status_code == 422
    assert gateway.calls == []


def test_streams_thinking_then_the_answer_in_openai_chunks() -> None:
    gateway = ScriptedGateway(
        AgentEvent.status("Planning"), AgentEvent.token("Fine"), AgentEvent.complete()
    )

    with client(gateway).stream("POST", "/v1/chat/completions", json=ask(True), headers=AUTH) as r:
        lines = [line for line in r.iter_lines() if line.startswith("data: ")]

    deltas = [json.loads(line[6:])["choices"][0]["delta"] for line in lines[:-1]]
    assert deltas == [
        {"role": "assistant", "content": ""},
        {"reasoning_content": "Planning\n"},
        {"content": "Fine"},
        {},
    ]
    assert json.loads(lines[-2][6:])["choices"][0]["finish_reason"] == "stop"
    assert lines[-1] == "data: [DONE]"
    _, turn, token = gateway.calls[0]
    assert turn == ChatTurn(ModelChoice("supervisor"), "how are the pods?", "chat-1")
    assert token.authorization == "Bearer abc"


def test_answers_whole_without_stream() -> None:
    gateway = ScriptedGateway(
        AgentEvent.status("x"), AgentEvent.final("Fine"), AgentEvent.complete()
    )

    body = client(gateway).post("/v1/chat/completions", json=ask(False), headers=AUTH).json()

    assert body["choices"][0]["message"] == {"role": "assistant", "content": "Fine"}


def test_errors_use_the_openai_shape() -> None:
    api = client(ScriptedGateway())

    no_token = api.post("/v1/chat/completions", json=ask(True))
    unknown = api.post("/v1/chat/completions", json=ask(True, model="nobody"), headers=AUTH)
    empty = api.post(
        "/v1/chat/completions",
        json=ask(True, messages=[{"role": "system", "content": "x"}]),
        headers=AUTH,
    )
    refused = client(RefusingGateway()).post("/v1/chat/completions", json=ask(True), headers=AUTH)

    assert (no_token.status_code, no_token.json()["error"]["type"]) == (401, "authentication_error")
    assert (unknown.status_code, unknown.json()["error"]["type"]) == (404, "model_not_found")
    assert empty.status_code == 400
    assert refused.status_code == 403
    assert refused.json()["error"]["message"] == "no role agent:supervisor"


def test_health_is_open() -> None:
    assert client(ScriptedGateway()).get("/actuator/health").status_code == 200


def test_the_last_chunk_names_the_models_that_answered() -> None:
    gateway = ScriptedGateway(
        AgentEvent.final("Fine", ("groq/gpt-oss-20b", LIGHTNING)), AgentEvent.complete()
    )

    with client(gateway).stream("POST", "/v1/chat/completions", json=ask(True), headers=AUTH) as r:
        chunks = [json.loads(line[6:]) for line in r.iter_lines() if line.startswith("data: {")]

    assert [chunk.get("agent_answered_by") for chunk in chunks] == [
        None,
        None,
        ["groq/gpt-oss-20b", LIGHTNING],
    ]
    assert chunks[-1]["choices"][0]["finish_reason"] == "stop"


def test_a_whole_answer_names_the_models_that_answered() -> None:
    gateway = ScriptedGateway(
        AgentEvent.final("Fine", ("groq/gpt-oss-20b",)), AgentEvent.complete()
    )

    body = client(gateway).post("/v1/chat/completions", json=ask(False), headers=AUTH).json()

    assert body["agent_answered_by"] == ["groq/gpt-oss-20b"]
