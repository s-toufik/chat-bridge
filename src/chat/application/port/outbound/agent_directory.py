from typing import Protocol, runtime_checkable

from chat.domain.model.agent import Agent


@runtime_checkable
class AgentDirectory(Protocol):
    async def agents(self) -> tuple[Agent, ...]: ...

    async def agent(self, name: str) -> Agent: ...
