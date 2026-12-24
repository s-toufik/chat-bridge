from chat.domain.model.agent import Agent
from chat.domain.model.chat_model import ChatModel

AGENT = Agent("supervisor", "Answers", "local", ("local", "nvidia/nemotron-3.5-lightning-30b-a3b"))


def test_an_agent_alone_keeps_its_name_and_title() -> None:
    entry = ChatModel(AGENT)

    assert (entry.id, entry.title, entry.description) == ("supervisor", "Supervisor", "Answers")


def test_an_agent_with_a_model_names_both() -> None:
    entry = ChatModel(AGENT, "nvidia/nemotron-3.5-lightning-30b-a3b")

    assert entry.id == "supervisor:nvidia/nemotron-3.5-lightning-30b-a3b"
    assert entry.title == "Supervisor · nemotron-3.5-lightning-30b-a3b"
