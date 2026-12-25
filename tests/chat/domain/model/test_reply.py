from chat.domain.model.agent_event import AgentEvent
from chat.domain.model.progress import Progress, ProgressKind
from chat.domain.model.reply import Reply
from chat.domain.model.reply_part import ReplyPart


def test_notes_go_to_thinking_once_each() -> None:
    reply = Reply()

    assert reply.take(AgentEvent.status("Planning")) == (ReplyPart.thinking("Planning\n"),)
    assert reply.take(AgentEvent.status("Planning")) == ()
    assert reply.take(
        AgentEvent.progressed(Progress(ProgressKind.TOOL, name="t", state="done"))
    ) == (ReplyPart.thinking("t answered\n"),)


def test_tokens_are_said_and_the_final_adds_only_what_is_missing() -> None:
    reply = Reply()
    reply.take(AgentEvent.token("Hello "))
    reply.take(AgentEvent.token("you"))

    parts = reply.take(AgentEvent.final("Hello you\n\n---\nReply **yes** to approve the plan"))

    assert parts == (ReplyPart.said("\n\n---\nReply **yes** to approve the plan"),)


def test_a_final_without_tokens_is_said_whole() -> None:
    assert Reply().take(AgentEvent.final("All good")) == (ReplyPart.said("All good"),)


def test_a_final_that_differs_from_the_tokens_adds_nothing() -> None:
    reply = Reply()
    reply.take(AgentEvent.token("draft"))

    assert reply.take(AgentEvent.final("something else")) == ()


def test_an_error_ends_the_reply_with_its_first_line() -> None:
    reply = Reply()
    reply.take(AgentEvent.token("Half"))

    parts = reply.take(AgentEvent.error("Model timed out\nTraceback ..."))

    assert parts == (ReplyPart.said("\n\n**The agent stopped**: Model timed out"),)
    assert reply.ended


def test_complete_ends_the_reply() -> None:
    reply = Reply()

    assert reply.take(AgentEvent.complete()) == ()
    assert reply.ended


def test_a_final_names_the_models_that_answered_after_its_text() -> None:
    parts = Reply().take(AgentEvent.final("All good", ("groq/gpt-oss-20b",)))

    assert parts == (ReplyPart.said("All good"), ReplyPart.answered_by(("groq/gpt-oss-20b",)))
