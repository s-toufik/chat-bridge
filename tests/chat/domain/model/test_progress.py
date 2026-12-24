from chat.domain.model.progress import PlanStep, Progress, ProgressKind


def test_a_plan_names_its_current_step() -> None:
    progress = Progress(
        ProgressKind.PLAN,
        steps=(PlanStep(1, "read the logs", "done"), PlanStep(2, "count errors", "current")),
    )

    assert progress.line() == "Step 2 of 2: count errors"


def test_a_plan_with_no_current_step_says_nothing() -> None:
    assert Progress(ProgressKind.PLAN, steps=(PlanStep(1, "a", "done"),)).line() is None


def test_a_tool_call_shows_its_arguments_shortened() -> None:
    progress = Progress(ProgressKind.TOOL, name="loki_query", state="running", detail="x" * 500)

    line = progress.line() or ""

    assert line.startswith("Using loki_query (")
    assert line.endswith("…)")
    assert len(line) < 160


def test_a_finished_and_a_failed_tool() -> None:
    assert Progress(ProgressKind.TOOL, name="t", state="done").line() == "t answered"
    assert Progress(ProgressKind.TOOL, name="t", state="failed", detail="boom").line() == (
        "t failed (boom)"
    )


def test_a_peer_agent_under_another_one() -> None:
    progress = Progress(
        ProgressKind.AGENT, path=("supervisor",), name="observation", state="working", detail="why"
    )

    assert progress.line() == "supervisor › Asking observation (why)"
