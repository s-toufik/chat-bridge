import pytest

from chat.domain.exception.invalid_turn import InvalidTurn
from chat.domain.model.model_choice import ModelChoice


@pytest.mark.parametrize(("agent", "model"), [("", None), (" ", "m"), ("supervisor", " ")])
def test_needs_an_agent_and_a_model_when_one_is_named(agent: str, model: str | None) -> None:
    with pytest.raises(InvalidTurn):
        ModelChoice(agent, model)
