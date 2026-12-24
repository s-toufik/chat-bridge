from typing import Protocol, runtime_checkable

from chat.domain.model.agent import Agent


@runtime_checkable
class ListAgentsPort(Protocol):
    async def handle(self) -> tuple[Agent, ...]: ...
