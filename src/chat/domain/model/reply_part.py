from dataclasses import dataclass
from enum import StrEnum


class ReplyPartKind(StrEnum):
    THINKING = "thinking"
    TEXT = "text"


@dataclass(frozen=True, slots=True)
class ReplyPart:
    kind: ReplyPartKind
    text: str

    @classmethod
    def thinking(cls, text: str) -> ReplyPart:
        return cls(ReplyPartKind.THINKING, text)

    @classmethod
    def said(cls, text: str) -> ReplyPart:
        return cls(ReplyPartKind.TEXT, text)
