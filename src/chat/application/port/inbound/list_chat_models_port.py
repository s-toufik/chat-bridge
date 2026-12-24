from typing import Protocol, runtime_checkable

from chat.domain.model.chat_model import ChatModel


@runtime_checkable
class ListChatModelsPort(Protocol):
    async def handle(self) -> tuple[ChatModel, ...]: ...
