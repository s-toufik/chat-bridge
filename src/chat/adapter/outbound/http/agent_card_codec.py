from typing import Any

from chat.domain.exception.agent_unavailable import AgentUnavailable
from chat.domain.model.agent import Agent

TURN_OPTIONS_SUFFIX: str = "/turn-options/v1"


def agent_of(name: str, card: Any) -> Agent:
    if not isinstance(card, dict):
        raise AgentUnavailable(f"Agent '{name}' sent no card")
    options = _turn_options(card)
    model = str(options.get("defaultModel") or "")
    if not model:
        raise AgentUnavailable(f"Agent '{name}' names no default model")
    return Agent(
        name=name,
        description=str(card.get("description") or ""),
        default_model=model,
        models=_models(options),
    )


def _turn_options(card: dict[str, Any]) -> dict[str, Any]:
    extensions = (card.get("capabilities") or {}).get("extensions") or []
    for extension in extensions:
        if str(extension.get("uri", "")).endswith(TURN_OPTIONS_SUFFIX):
            return extension.get("params") or {}
    return {}


def _models(options: dict[str, Any]) -> tuple[str, ...]:
    models = options.get("models")
    if not isinstance(models, list):
        return ()
    return tuple(str(model) for model in models if str(model).strip())
