from chat.domain.model.agent_event import AgentEvent, AgentEventKind
from chat.domain.model.reply_part import ReplyPart

ERROR_LIMIT: int = 300
STOPPED: str = "The agent stopped"


class Reply:
    def __init__(self) -> None:
        self._said: str = ""
        self._last_note: str | None = None
        self._ended: bool = False

    @property
    def ended(self) -> bool:
        return self._ended

    def take(self, event: AgentEvent) -> tuple[ReplyPart, ...]:
        match event.kind:
            case AgentEventKind.STATUS:
                return self._note(event.text)
            case AgentEventKind.PROGRESS:
                return self._note(event.progress.line() if event.progress else None)
            case AgentEventKind.TOKEN:
                return self._say(event.text)
            case AgentEventKind.FINAL:
                return self._say(self._rest_of(event.text)) + self._answered_by(event.answered_by)
            case AgentEventKind.ERROR:
                self._ended = True
                return (ReplyPart.said(self._stopped(event.text)),)
            case AgentEventKind.COMPLETE:
                self._ended = True
                return ()

    def _note(self, line: str | None) -> tuple[ReplyPart, ...]:
        text = (line or "").strip()
        if not text or text == self._last_note:
            return ()
        self._last_note = text
        return (ReplyPart.thinking(text + "\n"),)

    def _say(self, text: str) -> tuple[ReplyPart, ...]:
        if not text:
            return ()
        self._said += text
        return (ReplyPart.said(text),)

    @staticmethod
    def _answered_by(models: tuple[str, ...]) -> tuple[ReplyPart, ...]:
        return (ReplyPart.answered_by(models),) if models else ()

    def _rest_of(self, final: str) -> str:
        if not self._said:
            return final
        if final.startswith(self._said):
            return final[len(self._said) :]
        return ""

    def _stopped(self, error: str) -> str:
        reason = next((line.strip() for line in error.splitlines() if line.strip()), "")
        if len(reason) > ERROR_LIMIT:
            reason = reason[: ERROR_LIMIT - 1] + "…"
        lead = "\n\n" if self._said else ""
        return f"{lead}**{STOPPED}**" + (f": {reason}" if reason else ".")
