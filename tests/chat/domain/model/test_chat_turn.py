import pytest

from chat.domain.exception.invalid_turn import InvalidTurn
from chat.domain.model.chat_turn import ChatTurn
from chat.domain.model.model_choice import ModelChoice


@pytest.mark.parametrize(("message", "conversation"), [("  ", "c1"), ("hi", " ")])
def test_needs_a_message_and_a_conversation(message: str, conversation: str) -> None:
    with pytest.raises(InvalidTurn):
        ChatTurn(ModelChoice("supervisor"), message, conversation)
