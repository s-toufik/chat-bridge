from chat.application.port.outbound.agent_directory import AgentDirectory
from chat.domain.model.chat_model import ChatModel
from chat.domain.service.model_menu import ModelMenu


class ListChatModels:
    def __init__(self, directory: AgentDirectory, menu: ModelMenu) -> None:
        self._directory = directory
        self._menu = menu

    async def handle(self) -> tuple[ChatModel, ...]:
        return self._menu.entries(await self._directory.agents())
