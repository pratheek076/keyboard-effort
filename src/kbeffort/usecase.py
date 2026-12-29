"""Use-case language: ordered milestone tasks over a statechart.

Implements the `usecase-language` spec of the define-core-system change.

Text notation
-------------
    usecase NAME
    start X                 # a state, or a context meaning its initial state
    never KEY               # optional, repeatable
    avoid X                 # optional, repeatable; a state or a context
    T1: in C at S           # tasks in order; `in C`, `at S`, or both
    T2: in D

`#` starts a comment.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence

from .model import Edge, ModelError, Statechart


class UseCaseError(ValueError):
    """The use case is malformed or does not fit the model."""


@dataclass(frozen=True)
class Task:
    """A milestone: a postcondition on the state focus has just arrived at."""

    label: str
    context: str | None = None
    state: str | None = None


@dataclass(frozen=True)
class UseCase:
    name: str
    start: str
    tasks: tuple[Task, ...]
    never: frozenset[str] = field(default_factory=frozenset)
    avoid: frozenset[str] = field(default_factory=frozenset)

    def __post_init__(self) -> None:
        if not self.tasks:
            raise UseCaseError(f"use case {self.name}: it needs at least one task")


_TASK_LINE = re.compile(r"^(\S+)\s*:\s*(.*)$")


def _postcondition(body: str, where: str) -> tuple[str | None, str | None]:
    tokens = body.split()
    context: str | None = None
    state: str | None = None
    i = 0
    if i < len(tokens) and tokens[i] == "in":
        if i + 1 >= len(tokens):
            raise UseCaseError(f"{where}: 'in' needs a context")
        context = tokens[i + 1]
        i += 2
    if i < len(tokens) and tokens[i] == "at":
        if i + 1 >= len(tokens):
            raise UseCaseError(f"{where}: 'at' needs a state")
        state = tokens[i + 1]
        i += 2
    if i != len(tokens):
        raise UseCaseError(f"{where}: cannot read '{' '.join(tokens[i:])}'; expected 'in C', 'at S' or 'in C at S'")
    if context is None and state is None:
        raise UseCaseError(f"{where}: a task needs 'in C', 'at S' or both")
    return context, state


def parse(text: str) -> UseCase:
    """Read a use case from its text notation (syntax only; see `validate` for the model)."""
    name: str | None = None
    start: str | None = None
    never: set[str] = set()
    avoid: set[str] = set()
    tasks: list[Task] = []
    labels: set[str] = set()
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        where = f"line {number}"
        head, _, rest = line.partition(" ")
        rest = rest.strip()
        if head == "usecase":
            if not rest or " " in rest:
                raise UseCaseError(f"{where}: 'usecase' needs a single name")
            if name is not None:
                raise UseCaseError(f"{where}: the use case is already named {name}")
            name = rest
        elif head == "start":
            if not rest or " " in rest:
                raise UseCaseError(f"{where}: 'start' needs a single state or context")
            if start is not None:
                raise UseCaseError(f"{where}: the start is already given")
            start = rest
        elif head in ("never", "avoid"):
            if not rest or " " in rest:
                raise UseCaseError(f"{where}: '{head}' needs exactly one {'key' if head == 'never' else 'state or context'}")
            (never if head == "never" else avoid).add(rest)
        else:
            m = _TASK_LINE.match(line)
            if not m:
                raise UseCaseError(f"{where}: cannot read '{line}'")
            label, body = m.group(1), m.group(2)
            if label in labels:
                raise UseCaseError(f"{where}: task {label} is defined twice")
            labels.add(label)
            context, state = _postcondition(body, f"{where} (task {label})")
            tasks.append(Task(label, context, state))
    if name is None:
        raise UseCaseError("the use case needs a 'usecase NAME' line")
    if start is None:
        raise UseCaseError(f"use case {name}: it needs a 'start' line")
    return UseCase(name, start, tuple(tasks), frozenset(never), frozenset(avoid))


def load(path: str | Path) -> UseCase:
    return parse(Path(path).read_text(encoding="utf-8"))


# ------------------------------------------------------------------ against a model


def _known(chart: Statechart, name: str) -> bool:
    return name in chart.contexts or name in chart.states


def validate(uc: UseCase, chart: Statechart) -> None:
    """Reject a use case that names an unknown state or context."""
    if not _known(chart, uc.start):
        raise UseCaseError(f"use case {uc.name}: unknown start {uc.start}")
    for t in uc.tasks:
        if t.context is not None and t.context not in chart.contexts:
            raise UseCaseError(f"use case {uc.name}, task {t.label}: unknown context {t.context}")
        if t.state is not None and t.state not in chart.states:
            raise UseCaseError(f"use case {uc.name}, task {t.label}: unknown state {t.state}")
    for x in sorted(uc.avoid):
        if not _known(chart, x):
            raise UseCaseError(f"use case {uc.name}: 'avoid' names unknown state or context {x}")


def start_state(uc: UseCase, chart: Statechart) -> str:
    """A state is itself; a context means its initial state."""
    validate(uc, chart)
    try:
        return chart.resolve(uc.start)
    except ModelError as err:  # pragma: no cover - validate already covers this
        raise UseCaseError(str(err)) from err


def holds(task: Task, state: str, chart: Statechart) -> bool:
    """Does this state satisfy the task's postcondition? Membership follows the hierarchy."""
    if task.context is not None and not chart.in_context(state, task.context):
        return False
    if task.state is not None and state != task.state:
        return False
    return True


def is_avoided(uc: UseCase, state: str, chart: Statechart) -> bool:
    return any(state == x or (x in chart.contexts and chart.in_context(state, x)) for x in uc.avoid)


def key_allowed(uc: UseCase, key: str) -> bool:
    return key not in uc.never


# ------------------------------------------------- reference checker for a given walk


def completed_tasks(uc: UseCase, chart: Statechart, walk: Sequence[Edge]) -> int:
    """How many tasks the walk completes, in order, by the spec's rules.

    A task completes when a keystroke arrives at a state satisfying it while all earlier
    tasks are complete. The start completes nothing; at most one task completes per keystroke.
    """
    done = 0
    for e in walk:
        if done < len(uc.tasks) and holds(uc.tasks[done], e.dst, chart):
            done += 1
    return done


def realizes(uc: UseCase, chart: Statechart, walk: Sequence[Edge]) -> bool:
    """Does the walk realize the use case? Starts at the start, completes every task in
    order, and respects every restriction. This is the definition the search must agree with."""
    validate(uc, chart)
    here = start_state(uc, chart)
    for e in walk:
        if e.src != here or e not in chart.out(here):
            return False
        if not key_allowed(uc, e.key) or is_avoided(uc, e.dst, chart):
            return False
        here = e.dst
    return completed_tasks(uc, chart, walk) == len(uc.tasks)
