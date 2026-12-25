from dataclasses import dataclass

from chat.domain.exception.invalid_turn import InvalidTurn
from chat.domain.model.model_choice import ModelChoice


@dataclass(frozen=True, slots=True)
class ChatTurn:
    choice: ModelChoice
    message: str
    conversation_id: str
    auto_approve: bool = False

    def __post_init__(self) -> None:
        if not self.message.strip():
            raise InvalidTurn("There is no message from you to answer")
        if not self.conversation_id.strip():
            raise InvalidTurn("The conversation has no id")
