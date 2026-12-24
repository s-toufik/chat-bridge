from chat.application.use_case.list_chat_models import ListChatModels
from chat.domain.model.chat_model import ChatModel
from chat.domain.service.model_menu import ModelMenu
from tests.support.fakes import SUPERVISOR, StaticDirectory

LIGHTNING = "nvidia/nemotron-3.5-lightning-30b-a3b"


async def test_lists_the_menu_of_the_directory() -> None:
    use_case = ListChatModels(StaticDirectory(SUPERVISOR), ModelMenu((LIGHTNING,)))

    assert await use_case.handle() == (ChatModel(SUPERVISOR), ChatModel(SUPERVISOR, LIGHTNING))
