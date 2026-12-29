"""One test per scenario of the `usecase-language` spec (define-core-system change)."""

from pathlib import Path

import pytest

from kbeffort import Statechart, UseCaseError
from kbeffort import usecase as uc_mod
from kbeffort.usecase import completed_tasks, holds, parse, realizes, start_state, validate

EXAMPLES = Path(__file__).resolve().parent.parent / "examples" / "iiitb"


@pytest.fixture(scope="module")
def chart() -> Statechart:
    return Statechart.load(EXAMPLES / "model.json")


def follow(chart: Statechart, start: str, keys: list[str]):
    """The walk that presses `keys` one after another from `start`."""
    walk, here = [], start
    for k in keys:
        e = next(e for e in chart.out(here) if e.key == k)
        walk.append(e)
        here = e.dst
    return walk


# Both shortest walks of FindSupervisorDetails (spec: example-ui)
WALK_A = ["Tab", "Enter", "Tab", "Enter", "Tab", "Tab", "Enter", "Esc", "Esc", "Tab", "Enter", "Enter", "Tab", "Enter"]
WALK_B = ["Tab", "Enter", "Tab", "Enter", "Shift+Tab", "Shift+Tab", "Enter", "Esc", "Esc", "Tab", "Enter", "Enter", "Tab", "Enter"]


# ---------------------------------------------------------------- Use case structure


def test_well_formed_use_case_is_accepted(chart):
    uc = parse("usecase U\nstart S1\nT1: in S4\nT2: in S6 at 17\n")
    validate(uc, chart)
    assert uc.name == "U" and len(uc.tasks) == 2


def test_use_case_without_tasks_is_rejected():
    with pytest.raises(UseCaseError, match="at least one task"):
        parse("usecase U\nstart S1\n")


def test_use_case_without_a_start_or_a_name_is_rejected():
    with pytest.raises(UseCaseError, match="start"):
        parse("usecase U\nT1: in S4\n")
    with pytest.raises(UseCaseError, match="usecase NAME"):
        parse("start S1\nT1: in S4\n")


# ---------------------------------------------------------------------------- Start


def test_start_given_as_a_context(chart):
    uc = parse("usecase U\nstart S1\nT1: in S4\n")
    assert start_state(uc, chart) == "1"


def test_start_given_as_a_state(chart):
    uc = parse("usecase U\nstart 7\nT1: in S4\n")
    assert start_state(uc, chart) == "7"


# ------------------------------------------------------------------ Tasks are milestones


def test_declarative_task_is_satisfied_by_any_state_of_the_context(chart):
    (task,) = parse("usecase U\nstart 1\nT1: in S4\n").tasks
    assert [s for s in chart.states if holds(task, s, chart)] == ["14", "15", "16"]


def test_context_and_state_together(chart):
    (task,) = parse("usecase U\nstart 1\nT1: in S6 at 17\n").tasks
    assert [s for s in chart.states if holds(task, s, chart)] == ["17"]
    (wrong,) = parse("usecase U\nstart 1\nT1: in S3 at 17\n").tasks
    assert not any(holds(wrong, s, chart) for s in chart.states)


def test_a_task_names_no_route_or_keystrokes():
    with pytest.raises(UseCaseError):
        parse("usecase U\nstart 1\nT1: in S4 press Enter\n")


# ---------------------------------------------------------------------------- Targets


def test_composite_target(chart):
    (task,) = parse("usecase U\nstart 1\nT1: in S2\n").tasks
    assert all(holds(task, s, chart) for s in ("4", "5", "6"))
    assert not holds(task, "1", chart)


def test_basic_state_and_state_only_targets(chart):
    (task,) = parse("usecase U\nstart 1\nT1: at 9\n").tasks
    assert [s for s in chart.states if holds(task, s, chart)] == ["9"]


# ------------------------------------------------------ Membership follows the hierarchy


def test_inside_a_nested_context(chart):
    in_s2, in_s1, in_s3 = (parse(f"usecase U\nstart 1\nT1: in {c}\n").tasks[0] for c in ("S2", "S1", "S3"))
    assert holds(in_s2, "5", chart) and holds(in_s1, "5", chart)
    assert not holds(in_s3, "5", chart)


# ------------------------------------------------------------------ Temporal ordering


def test_out_of_order_visit_does_not_count(chart):
    uc = parse("usecase U\nstart 1\nT1: in S3\nT2: in S2\n")
    # visits the dropdown S2 first (4), then reaches S3 (7)
    walk = follow(chart, "1", ["Tab", "Enter", "Tab", "Enter"])
    assert [e.dst for e in walk] == ["2", "4", "5", "7"]
    assert completed_tasks(uc, chart, walk) == 1
    assert not realizes(uc, chart, walk)


# ------------------------------------------------------------------- Task completion


def test_start_already_satisfies_the_first_task(chart):
    uc = parse("usecase U\nstart S1\nT1: in S1\n")
    assert completed_tasks(uc, chart, []) == 0
    assert completed_tasks(uc, chart, follow(chart, "1", ["Tab"])) == 1


def test_completion_on_arrival_and_one_task_per_keystroke(chart):
    uc = parse("usecase U\nstart 1\nT1: in S1\nT2: in S1\n")
    walk = follow(chart, "1", ["Tab", "Tab"])
    assert completed_tasks(uc, chart, walk[:1]) == 1
    assert completed_tasks(uc, chart, walk) == 2


# ----------------------------------------------------------------------- Realization


def test_reaching_the_goal_is_not_enough(chart):
    uc = parse((EXAMPLES / "find_supervisor.uc").read_text())
    shortcut = follow(chart, "1", ["Tab", "Enter", "Enter", "Tab", "Enter"])
    assert shortcut[-1].dst == "17"
    assert not realizes(uc, chart, shortcut)


def test_many_realizing_walks(chart):
    uc = parse((EXAMPLES / "find_supervisor.uc").read_text())
    a, b = follow(chart, "1", WALK_A), follow(chart, "1", WALK_B)
    assert a != b
    assert realizes(uc, chart, a) and realizes(uc, chart, b)


def test_a_walk_must_start_at_the_start_and_use_model_transitions(chart):
    uc = parse((EXAMPLES / "find_supervisor.uc").read_text())
    assert not realizes(uc, chart, follow(chart, "1", WALK_A)[1:])


# ------------------------------------------------------------------------ Restrictions


def test_forbidden_key(chart):
    uc = parse((EXAMPLES / "no_esc.uc").read_text())
    assert uc.never == {"Esc"}
    assert not realizes(uc, chart, follow(chart, "1", WALK_A))


def test_forbidden_context(chart):
    uc = parse("usecase U\nstart S1\navoid S5\nT1: in S6 at 17\n")
    direct = follow(chart, "1", ["Tab", "Enter", "Enter", "Tab", "Enter"])  # passes through S5
    assert not realizes(uc, chart, direct)
    assert uc_mod.is_avoided(uc, "12", chart) and not uc_mod.is_avoided(uc, "7", chart)


def test_forbidden_state(chart):
    uc = parse("usecase U\nstart S1\navoid 12\nT1: in S6\n")
    assert uc_mod.is_avoided(uc, "12", chart) and not uc_mod.is_avoided(uc, "11", chart)


# ----------------------------------------------------------------------- Text notation


def test_reading_a_use_case_file():
    uc = parse("# a comment\nusecase Find\nstart S1\nT1: in S4   # Student Details\nT2: in S6 at 17\n")
    assert uc.name == "Find" and uc.start == "S1"
    assert [(t.label, t.context, t.state) for t in uc.tasks] == [("T1", "S4", None), ("T2", "S6", "17")]


def test_the_example_files_all_parse(chart):
    for path in sorted(EXAMPLES.glob("*.uc")):
        validate(uc_mod.load(path), chart)


def test_malformed_lines_are_rejected_with_the_line_number():
    with pytest.raises(UseCaseError, match="line 3"):
        parse("usecase U\nstart S1\nT1: sometimes S4\n")
    with pytest.raises(UseCaseError, match="line 2"):
        parse("usecase U\nwhatever\n")
    with pytest.raises(UseCaseError, match="defined twice"):
        parse("usecase U\nstart S1\nT1: in S4\nT1: in S6\n")


# ------------------------------------------------------------------------- Validation


def test_unknown_context_names_the_identifier(chart):
    uc = parse("usecase U\nstart S1\nT1: in S9\n")
    with pytest.raises(UseCaseError, match="S9"):
        validate(uc, chart)


def test_unknown_state_start_and_avoid_name_the_identifier(chart):
    with pytest.raises(UseCaseError, match="ghost"):
        validate(parse("usecase U\nstart S1\nT1: at ghost\n"), chart)
    with pytest.raises(UseCaseError, match="nowhere"):
        validate(parse("usecase U\nstart nowhere\nT1: in S4\n"), chart)
    with pytest.raises(UseCaseError, match="S7"):
        validate(parse("usecase U\nstart S1\navoid S7\nT1: in S4\n"), chart)


@pytest.mark.parametrize(
    "text, message",
    [
        ("usecase U\nstart S1\nT1: in\n", "'in' needs a context"),
        ("usecase U\nstart S1\nT1: in S4 at\n", "'at' needs a state"),
        ("usecase U\nstart S1\nT1:\n", "needs 'in C'"),
        ("usecase\nstart S1\nT1: in S4\n", "single name"),
        ("usecase A\nusecase B\nstart S1\nT1: in S4\n", "already named A"),
        ("usecase U\nstart\nT1: in S4\n", "single state or context"),
        ("usecase U\nstart S1\nstart S2\nT1: in S4\n", "already given"),
        ("usecase U\nstart S1\nnever\nT1: in S4\n", "exactly one key"),
        ("usecase U\nstart S1\navoid S2 S3\nT1: in S4\n", "exactly one state or context"),
    ],
)
def test_more_malformed_use_cases(text, message):
    with pytest.raises(UseCaseError, match=message):
        parse(text)
