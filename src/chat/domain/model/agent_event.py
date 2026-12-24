from dataclasses import dataclass
from enum import StrEnum

from chat.domain.model.progress import Progress


class AgentEventKind(StrEnum):
    STATUS = "status"
    PROGRESS = "progress"
    TOKEN = "token"
    FINAL = "final"
    ERROR = "error"
    COMPLETE = "complete"


@dataclass(frozen=True, slots=True)
class AgentEvent:
    kind: AgentEventKind
    text: str = ""
    progress: Progress | None = None

    @classmethod
    def status(cls, text: str) -> AgentEvent:
        return cls(AgentEventKind.STATUS, text)

    @classmethod
    def progressed(cls, progress: Progress) -> AgentEvent:
        return cls(AgentEventKind.PROGRESS, progress=progress)

    @classmethod
    def token(cls, text: str) -> AgentEvent:
        return cls(AgentEventKind.TOKEN, text)

    @classmethod
    def final(cls, text: str) -> AgentEvent:
        return cls(AgentEventKind.FINAL, text)

    @classmethod
    def error(cls, text: str) -> AgentEvent:
        return cls(AgentEventKind.ERROR, text)

    @classmethod
    def complete(cls) -> AgentEvent:
        return cls(AgentEventKind.COMPLETE)
