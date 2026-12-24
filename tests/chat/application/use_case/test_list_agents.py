from chat.application.use_case.list_agents import ListAgents
from tests.support.fakes import SUPERVISOR, StaticDirectory


async def test_lists_the_directory() -> None:
    assert await ListAgents(StaticDirectory(SUPERVISOR)).handle() == (SUPERVISOR,)
