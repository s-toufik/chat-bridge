from dataclasses import dataclass
from enum import StrEnum

DETAIL_LIMIT: int = 120
PATH_SEPARATOR: str = " › "


class ProgressKind(StrEnum):
    PLAN = "plan"
    TOOL = "tool"
    AGENT = "agent"


class StepState(StrEnum):
    DONE = "done"
    CURRENT = "current"
    TO_DO = "todo"


class ToolState(StrEnum):
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"


AGENT_WORKING: str = "working"


@dataclass(frozen=True, slots=True)
class PlanStep:
    number: int
    action: str
    state: str


@dataclass(frozen=True, slots=True)
class Progress:
    kind: ProgressKind
    path: tuple[str, ...] = ()
    steps: tuple[PlanStep, ...] = ()
    name: str = ""
    state: str = ""
    detail: str = ""

    def line(self) -> str | None:
        note: str | None = self._note()
        if note is None:
            return None
        return "".join(f"{agent}{PATH_SEPARATOR}" for agent in self.path) + note

    def _note(self) -> str | None:
        match self.kind:
            case ProgressKind.PLAN:
                return self._current_step()
            case ProgressKind.TOOL:
                return self._tool()
            case ProgressKind.AGENT:
                return self._agent()

    def _current_step(self) -> str | None:
        current = next((step for step in self.steps if step.state == StepState.CURRENT), None)
        if current is None:
            return None
        return f"Step {current.number} of {len(self.steps)}: {current.action}"

    def _tool(self) -> str | None:
        match self.state:
            case ToolState.RUNNING:
                return f"Using {self.name}" + _with(self.detail)
            case ToolState.DONE:
                return f"{self.name} answered"
            case ToolState.FAILED:
                return f"{self.name} failed" + _with(self.detail)
        return None

    def _agent(self) -> str | None:
        if self.state == AGENT_WORKING:
            return f"Asking {self.name}" + _with(self.detail)
        return f"{self.name}: {self.state}" if self.state else None


def _with(detail: str) -> str:
    text = " ".join(detail.split())
    if not text:
        return ""
    if len(text) > DETAIL_LIMIT:
        text = text[: DETAIL_LIMIT - 1] + "…"
    return f" ({text})"
