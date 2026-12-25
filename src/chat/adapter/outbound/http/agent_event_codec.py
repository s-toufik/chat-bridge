import json
from typing import Any

from chat.domain.model.agent_event import AgentEvent, AgentEventKind
from chat.domain.model.progress import PlanStep, Progress, ProgressKind

ANSWERED_BY: str = "answered_by"


def event_of(name: str, data: str) -> AgentEvent | None:
    try:
        fields: Any = json.loads(data)
    except ValueError:
        return None
    if not isinstance(fields, dict):
        return None
    try:
        kind = AgentEventKind(name)
    except ValueError:
        return None
    content = str(fields.get("content") or "")
    match kind:
        case AgentEventKind.PROGRESS:
            progress = _progress(content)
            return AgentEvent.progressed(progress) if progress else None
        case AgentEventKind.COMPLETE:
            return AgentEvent.complete()
        case AgentEventKind.ERROR:
            return AgentEvent.error(content or str(fields.get("error") or ""))
        case AgentEventKind.FINAL:
            return AgentEvent.final(content, _answered_by(fields.get("metadata")))
        case _:
            return AgentEvent(kind, content)


def _answered_by(metadata: Any) -> tuple[str, ...]:
    raw = metadata.get(ANSWERED_BY) if isinstance(metadata, dict) else None
    if not isinstance(raw, str):
        return ()
    return tuple(model.strip() for model in raw.split(",") if model.strip())


def _progress(content: str) -> Progress | None:
    try:
        fields: Any = json.loads(content)
        kind = ProgressKind(fields.get("kind"))
    except ValueError, TypeError, AttributeError:
        return None
    return Progress(
        kind=kind,
        path=tuple(str(agent) for agent in fields.get("path") or ()),
        steps=tuple(
            PlanStep(
                int(step.get("number", 0)), str(step.get("action", "")), str(step.get("state", ""))
            )
            for step in fields.get("steps") or ()
        ),
        name=str(fields.get("name") or ""),
        state=str(fields.get("state") or ""),
        detail=str(fields.get("detail") or ""),
    )
