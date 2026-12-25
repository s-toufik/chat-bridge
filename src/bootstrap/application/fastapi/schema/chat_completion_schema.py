from pydantic import BaseModel, ConfigDict

from chat.domain.model.chat_turn import ChatTurn
from chat.domain.model.model_choice import ModelChoice
from chat.domain.model.thinking import Thinking

USER_ROLE: str = "user"
TEXT_PART: str = "text"


class ContentPartSchema(BaseModel):
    model_config = ConfigDict(extra="ignore")

    type: str
    text: str | None = None


class MessageSchema(BaseModel):
    model_config = ConfigDict(extra="ignore")

    role: str
    content: str | list[ContentPartSchema] | None = None

    def text(self) -> str:
        if isinstance(self.content, str):
            return self.content
        return "\n".join(
            part.text for part in self.content or () if part.type == TEXT_PART and part.text
        )


class ChatCompletionRequestSchema(BaseModel):
    model_config = ConfigDict(extra="ignore")

    model: str
    agent_model: str | None = None
    agent_thinking: Thinking | None = None
    agent_auto_approve: bool = False
    messages: list[MessageSchema]
    stream: bool = False

    def to_turn(self, conversation_id: str) -> ChatTurn:
        last = next(
            (message for message in reversed(self.messages) if message.role == USER_ROLE), None
        )
        return ChatTurn(
            ModelChoice(self.model, self.agent_model, self.agent_thinking),
            last.text() if last else "",
            conversation_id,
            self.agent_auto_approve,
        )
