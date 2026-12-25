from dataclasses import dataclass
from enum import StrEnum


class ReplyPartKind(StrEnum):
    THINKING = "thinking"
    TEXT = "text"
    ANSWERED_BY = "answered_by"


@dataclass(frozen=True, slots=True)
class ReplyPart:
    kind: ReplyPartKind
    text: str = ""
    models: tuple[str, ...] = ()

    @classmethod
    def thinking(cls, text: str) -> ReplyPart:
        return cls(ReplyPartKind.THINKING, text)

    @classmethod
    def said(cls, text: str) -> ReplyPart:
        return cls(ReplyPartKind.TEXT, text)

    @classmethod
    def answered_by(cls, models: tuple[str, ...]) -> ReplyPart:
        return cls(ReplyPartKind.ANSWERED_BY, models=models)
