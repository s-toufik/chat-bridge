import httpx
import pytest

from chat.adapter.outbound.http.agent_card_directory import AgentCardDirectory
from chat.adapter.outbound.http.agent_urls import AgentUrls
from chat.domain.exception.agent_unavailable import AgentUnavailable
from chat.domain.exception.unknown_agent import UnknownAgent
from chat.domain.model.agent import Agent

URLS = AgentUrls.of("http://agent-{name}/api/agents/{name}", "supervisor,travel")


def card(model: str, *others: str) -> dict:
    return {
        "name": "ignored",
        "description": "does things",
        "capabilities": {
            "extensions": [
                {"uri": "https://example.com/other/v1", "params": {}},
                {
                    "uri": "https://github.com/you/agent-runtime/a2a/turn-options/v1",
                    "params": {"defaultModel": model, "models": [model, *others]},
                },
            ]
        },
    }


class QuietLogger:
    def __init__(self) -> None:
        self.warnings: list[str] = []

    def warning(self, message: str) -> None:
        self.warnings.append(message)


def directory(handler, clock=lambda: 0.0) -> tuple[AgentCardDirectory, QuietLogger]:
    logger = QuietLogger()
    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    return AgentCardDirectory(http, URLS, 60, logger, clock), logger  # ty: ignore[invalid-argument-type]


async def test_lists_the_agents_that_answer_and_logs_the_others() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if "agent-travel" in str(request.url):
            return httpx.Response(503)
        return httpx.Response(200, json=card("qwen3-8b"))

    agents, logger = directory(handler)

    assert await agents.agents() == (Agent("supervisor", "does things", "qwen3-8b", ("qwen3-8b",)),)
    assert len(logger.warnings) == 1


async def test_keeps_a_card_for_its_ttl() -> None:
    calls: list[str] = []
    now = [0.0]

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        return httpx.Response(200, json=card(f"m{len(calls)}"))

    agents, _ = directory(handler, clock=lambda: now[0])

    assert (await agents.agent("supervisor")).default_model == "m1"
    now[0] = 30
    assert (await agents.agent("supervisor")).default_model == "m1"
    now[0] = 61
    assert (await agents.agent("supervisor")).default_model == "m2"


async def test_an_unknown_name_and_a_card_without_model() -> None:
    agents, _ = directory(lambda _request: httpx.Response(200, json={"description": "x"}))

    with pytest.raises(UnknownAgent):
        await agents.agent("nobody")
    with pytest.raises(AgentUnavailable):
        await agents.agent("supervisor")
