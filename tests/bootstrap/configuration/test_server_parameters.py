from pathlib import Path

import pytest

from bootstrap.configuration.application_configuration import SetApplicationConfiguration
from bootstrap.configuration.server_parameters import ServerParameters
from bootstrap.configuration.settings import ProcessSettings
from bootstrap.constant import SERVER_NAME

CONFIG = Path(__file__).parents[3] / "config"


def test_reads_the_agents_and_timeouts_from_the_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AGENT_URL", "http://agent-{name}.apps.svc/api/agents/{name}")
    monkeypatch.setenv("AGENTS", "supervisor,travel")
    monkeypatch.setenv("READ_TIMEOUT", "90")

    configuration = SetApplicationConfiguration(ProcessSettings(SERVER_NAME, "debug", CONFIG))()
    parameters = ServerParameters.of(configuration.server.asgi(SERVER_NAME))

    assert parameters.agents.names == ("supervisor", "travel")
    assert parameters.read_timeout == 90
    assert parameters.connect_timeout == 5
    assert parameters.card_ttl_seconds == 300
