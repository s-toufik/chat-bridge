import pytest

from chat.adapter.outbound.http.agent_urls import AgentUrls


def test_builds_each_agent_url_from_the_template() -> None:
    urls = AgentUrls.of("http://agent-{name}.apps.svc/api/agents/{name}/", " supervisor, travel ,")

    assert urls.names == ("supervisor", "travel")
    assert urls.api2a("travel") == "http://agent-travel.apps.svc/api/agents/travel/v1/api2a"
    assert urls.card("supervisor") == (
        "http://agent-supervisor.apps.svc/api/agents/supervisor/.well-known/agent-card.json"
    )
    assert urls.knows("travel") and not urls.knows("nobody")


@pytest.mark.parametrize(
    ("template", "names"),
    [("http://agent/api", "a"), ("http://{name}", ""), ("http://{name}", "a,a")],
)
def test_refuses_a_bad_configuration(template: str, names: str) -> None:
    with pytest.raises(ValueError):
        AgentUrls.of(template, names)
