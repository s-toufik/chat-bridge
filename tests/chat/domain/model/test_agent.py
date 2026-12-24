import pytest

from chat.domain.exception.unknown_model import UnknownModel
from chat.domain.model.agent import Agent

AGENT = Agent("supervisor", "", "local", ("local", "cloud-small", "cloud-large"))


def test_titles_the_agent_name() -> None:
    assert Agent("travel-planner", "", "m").title == "Travel Planner"


def test_a_requested_model_wins_when_the_agent_offers_it() -> None:
    assert AGENT.model_for("cloud-large", "cloud-small") == "cloud-large"


def test_a_requested_model_the_agent_lacks_is_refused() -> None:
    with pytest.raises(UnknownModel):
        AGENT.model_for("elsewhere", None)


def test_without_a_request_the_preferred_model_then_the_agent_default() -> None:
    assert AGENT.model_for(None, "cloud-small") == "cloud-small"
    assert AGENT.model_for(None, "elsewhere") == "local"
    assert AGENT.model_for(None, None) == "local"


def test_an_agent_without_a_list_accepts_only_its_default() -> None:
    assert Agent("travel", "", "m").accepted_models == ("m",)
