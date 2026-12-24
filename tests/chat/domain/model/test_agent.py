from chat.domain.model.agent import Agent


def test_titles_the_agent_name() -> None:
    assert Agent("travel-planner", "", "m").title == "Travel Planner"
