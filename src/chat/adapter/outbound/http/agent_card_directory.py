import asyncio
import time
from collections.abc import Callable

import httpx
from pycraftcore.logger.port import Logger

from chat.adapter.outbound.http.agent_card_codec import agent_of
from chat.adapter.outbound.http.agent_urls import AgentUrls
from chat.domain.exception.agent_unavailable import AgentUnavailable
from chat.domain.exception.unknown_agent import UnknownAgent
from chat.domain.model.agent import Agent


class AgentCardDirectory:
    def __init__(
        self,
        http: httpx.AsyncClient,
        urls: AgentUrls,
        ttl_seconds: float,
        logger: Logger,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._http = http
        self._urls = urls
        self._ttl = ttl_seconds
        self._logger = logger
        self._clock = clock
        self._cards: dict[str, tuple[float, Agent]] = {}

    async def agents(self) -> tuple[Agent, ...]:
        found = await asyncio.gather(
            *(self._lookup(name) for name in self._urls.names), return_exceptions=True
        )
        agents: list[Agent] = []
        for name, result in zip(self._urls.names, found, strict=True):
            if isinstance(result, Agent):
                agents.append(result)
            else:
                self._logger.warning(f"agent '{name}' left out of the models: {result}")
        return tuple(agents)

    async def agent(self, name: str) -> Agent:
        if not self._urls.knows(name):
            raise UnknownAgent(f"No agent is named '{name}'")
        return await self._lookup(name)

    async def _lookup(self, name: str) -> Agent:
        now = self._clock()
        cached = self._cards.get(name)
        if cached is not None and now - cached[0] < self._ttl:
            return cached[1]
        try:
            response = await self._http.get(self._urls.card(name))
            response.raise_for_status()
            card = response.json()
        except (httpx.HTTPError, ValueError) as exception:
            raise AgentUnavailable(f"Agent '{name}' does not answer") from exception
        agent = agent_of(name, card)
        self._cards[name] = (now, agent)
        return agent
