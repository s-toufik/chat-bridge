from functools import cached_property

import httpx
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor

from bootstrap.di.base_di import BaseDI
from chat.adapter.outbound.http.agent_card_directory import AgentCardDirectory
from chat.adapter.outbound.http.api2a_gateway import Api2aGateway

__all__ = ["ChatDI"]


class ChatDI(BaseDI):
    @cached_property
    def _agent_http(self) -> httpx.AsyncClient:
        parameters = self._server_parameters
        client = httpx.AsyncClient(
            timeout=httpx.Timeout(parameters.read_timeout, connect=parameters.connect_timeout)
        )
        HTTPXClientInstrumentor.instrument_client(client)
        return client

    @cached_property
    def _agent_directory(self) -> AgentCardDirectory:
        return AgentCardDirectory(
            self._agent_http,
            self._server_parameters.agents,
            self._server_parameters.card_ttl_seconds,
            self._logging,
        )

    @cached_property
    def _agent_gateway(self) -> Api2aGateway:
        return Api2aGateway(self._agent_http, self._server_parameters.agents)

    async def _close_agent_http(self) -> None:
        client: httpx.AsyncClient | None = self.__dict__.pop("_agent_http", None)
        if client is not None:
            await client.aclose()
