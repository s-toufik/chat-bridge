import pytest

from chat.domain.exception.invalid_turn import InvalidTurn
from chat.domain.model.chat_turn import ChatTurn


@pytest.mark.parametrize(
    ("agent", "message", "conversation"),
    [("", "hi", "c1"), ("supervisor", "  ", "c1"), ("supervisor", "hi", " ")],
)
def test_needs_an_agent_a_message_and_a_conversation(
    agent: str, message: str, conversation: str
) -> None:
    with pytest.raises(InvalidTurn):
        ChatTurn(agent, message, conversation)
