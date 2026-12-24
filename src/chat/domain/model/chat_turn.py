from dataclasses import dataclass

from chat.domain.exception.invalid_turn import InvalidTurn


@dataclass(frozen=True, slots=True)
class ChatTurn:
    agent: str
    message: str
    conversation_id: str

    def __post_init__(self) -> None:
        if not self.agent.strip():
            raise InvalidTurn("Pick an agent as the model")
        if not self.message.strip():
            raise InvalidTurn("There is no message from you to answer")
        if not self.conversation_id.strip():
            raise InvalidTurn("The conversation has no id")
