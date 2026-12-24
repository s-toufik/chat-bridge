from typing import Any

from chat.domain.exception.agent_unavailable import AgentUnavailable
from chat.domain.model.agent import Agent


def agent_of(name: str, card: Any) -> Agent:
    if not isinstance(card, dict):
        raise AgentUnavailable(f"Agent '{name}' sent no card")
    return Agent(name=name, description=str(card.get("description") or ""))
