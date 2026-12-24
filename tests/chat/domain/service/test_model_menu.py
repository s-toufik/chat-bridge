from chat.domain.model.agent import Agent
from chat.domain.model.chat_model import ChatModel
from chat.domain.service.model_menu import ModelMenu

SUPERVISOR = Agent("supervisor", "", "local", ("local", "cloud-small", "cloud-large"))
TRAVEL = Agent("travel", "", "local", ("local", "cloud-small"))


def test_lists_each_agent_then_the_shown_models_it_offers() -> None:
    menu = ModelMenu(("cloud-large", "cloud-small"))

    assert menu.entries((SUPERVISOR, TRAVEL)) == (
        ChatModel(SUPERVISOR),
        ChatModel(SUPERVISOR, "cloud-large"),
        ChatModel(SUPERVISOR, "cloud-small"),
        ChatModel(TRAVEL),
        ChatModel(TRAVEL, "cloud-small"),
    )


def test_without_shown_models_only_the_agents() -> None:
    assert ModelMenu().entries((SUPERVISOR,)) == (ChatModel(SUPERVISOR),)
