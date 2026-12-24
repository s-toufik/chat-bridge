from dataclasses import dataclass

from pycraftcore.application_configuration.model import AsgiServer

from chat.adapter.outbound.http.agent_urls import AgentUrls


@dataclass(frozen=True, slots=True)
class ServerParameters:
    agents: AgentUrls
    card_ttl_seconds: float
    connect_timeout: float
    read_timeout: float

    def __post_init__(self) -> None:
        if self.card_ttl_seconds < 0 or self.connect_timeout <= 0 or self.read_timeout <= 0:
            raise ValueError("Timeouts must be positive and the card TTL not negative")

    @classmethod
    def of(cls, server: AsgiServer) -> ServerParameters:
        parameters = server.parameters
        return cls(
            agents=AgentUrls.of(str(parameters["agent_url"]), str(parameters["agents"])),
            card_ttl_seconds=float(parameters["card_ttl_seconds"]),
            connect_timeout=float(parameters["connect_timeout"]),
            read_timeout=float(parameters["read_timeout"]),
        )
