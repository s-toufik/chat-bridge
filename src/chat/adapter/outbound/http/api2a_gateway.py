import json
from collections.abc import AsyncGenerator
from http import HTTPStatus
from typing import Any

import httpx
from httpx_sse import EventSource

from chat.adapter.outbound.http.agent_event_codec import event_of
from chat.adapter.outbound.http.agent_urls import AgentUrls
from chat.domain.exception.agent_refused import AgentRefused
from chat.domain.exception.agent_unavailable import AgentUnavailable
from chat.domain.model.agent import Agent
from chat.domain.model.agent_event import AgentEvent
from chat.domain.model.bearer_token import BearerToken
from chat.domain.model.chat_turn import ChatTurn

REFUSALS: frozenset[int] = frozenset({HTTPStatus.UNAUTHORIZED, HTTPStatus.FORBIDDEN})
DETAIL_LIMIT: int = 300


class Api2aGateway:
    def __init__(self, http: httpx.AsyncClient, urls: AgentUrls) -> None:
        self._http = http
        self._urls = urls

    async def open(
        self, agent: Agent, turn: ChatTurn, token: BearerToken
    ) -> AsyncGenerator[AgentEvent]:
        request = self._http.build_request(
            "POST",
            self._urls.api2a(agent.name),
            json=_payload(turn),
            headers={"Authorization": token.authorization, "Accept": "text/event-stream"},
        )
        try:
            response = await self._http.send(request, stream=True)
        except httpx.HTTPError as exception:
            raise AgentUnavailable(f"Agent '{agent.name}' does not answer") from exception
        if response.status_code >= HTTPStatus.BAD_REQUEST:
            detail = await _detail(response)
            if response.status_code in REFUSALS:
                raise AgentRefused(response.status_code, detail or "The agent refused you")
            raise AgentUnavailable(
                f"Agent '{agent.name}' answered {response.status_code}: {detail}"
            )
        return _events(response)


def _payload(turn: ChatTurn) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "message": turn.message,
        "request_id": turn.conversation_id,
        "auto_approve": turn.auto_approve,
    }
    if turn.choice.model is not None:
        payload["model_name"] = turn.choice.model
    if turn.choice.thinking is not None:
        payload["thinking"] = turn.choice.thinking.value
    return payload


async def _events(response: httpx.Response) -> AsyncGenerator[AgentEvent]:
    try:
        async for message in EventSource(response).aiter_sse():
            event = event_of(message.event, message.data)
            if event is not None:
                yield event
    except httpx.HTTPError as exception:
        yield AgentEvent.error(f"the connection to the agent broke ({type(exception).__name__})")
    finally:
        await response.aclose()


async def _detail(response: httpx.Response) -> str:
    try:
        body = (await response.aread()).decode(errors="replace")
    finally:
        await response.aclose()
    return " ".join(_reason(body).split())[:DETAIL_LIMIT]


def _reason(body: str) -> str:
    try:
        fields: Any = json.loads(body)
    except ValueError:
        return body
    if isinstance(fields, dict) and isinstance(fields.get("detail"), str):
        return fields["detail"]
    return body
