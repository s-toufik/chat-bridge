import pytest

from chat.domain.exception.invalid_turn import InvalidTurn
from chat.domain.model.model_choice import ModelChoice


@pytest.mark.parametrize(
    ("model_id", "choice"),
    [
        ("supervisor", ModelChoice("supervisor")),
        (
            "supervisor:nvidia/nemotron-3.5-lightning-30b-a3b",
            ModelChoice("supervisor", "nvidia/nemotron-3.5-lightning-30b-a3b"),
        ),
        ("travel:org/model:free", ModelChoice("travel", "org/model:free")),
    ],
)
def test_reads_the_agent_and_its_model_from_the_id(model_id: str, choice: ModelChoice) -> None:
    assert ModelChoice.of(model_id) == choice
    assert choice.id == model_id


@pytest.mark.parametrize("model_id", ["", ":model", "supervisor:", "supervisor: "])
def test_needs_an_agent_and_a_model_when_one_is_named(model_id: str) -> None:
    with pytest.raises(InvalidTurn):
        ModelChoice.of(model_id)
