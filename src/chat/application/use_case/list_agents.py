from chat.application.port.outbound.agent_directory import AgentDirectory
from chat.domain.model.agent import Agent


class ListAgents:
    def __init__(self, directory: AgentDirectory) -> None:
        self._directory = directory

    async def handle(self) -> tuple[Agent, ...]:
        return await self._directory.agents()
