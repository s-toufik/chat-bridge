from typing import Any

from chat.domain.exception.agent_unavailable import AgentUnavailable
from chat.domain.model.agent import Agent

TURN_OPTIONS_SUFFIX: str = "/turn-options/v1"


def agent_of(name: str, card: Any) -> Agent:
    if not isinstance(card, dict):
        raise AgentUnavailable(f"Agent '{name}' sent no card")
    model = _default_model(card)
    if not model:
        raise AgentUnavailable(f"Agent '{name}' names no default model")
    return Agent(name=name, description=str(card.get("description") or ""), default_model=model)


def _default_model(card: dict[str, Any]) -> str:
    extensions = (card.get("capabilities") or {}).get("extensions") or []
    for extension in extensions:
        if str(extension.get("uri", "")).endswith(TURN_OPTIONS_SUFFIX):
            return str((extension.get("params") or {}).get("defaultModel") or "")
    return ""
