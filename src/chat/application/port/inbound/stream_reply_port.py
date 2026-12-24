from collections.abc import AsyncGenerator
from typing import Protocol, runtime_checkable

from chat.domain.model.bearer_token import BearerToken
from chat.domain.model.chat_turn import ChatTurn
from chat.domain.model.reply_part import ReplyPart


@runtime_checkable
class StreamReplyPort(Protocol):
    async def handle(self, turn: ChatTurn, token: BearerToken) -> AsyncGenerator[ReplyPart]: ...
