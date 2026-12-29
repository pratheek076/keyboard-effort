"""Effort of a use case: the shortest realizing walk of the statechart.

Implements the `effort-search` spec of the define-core-system change.

A use case with n tasks compiles to a chain automaton with stages 0..n. Pairing it with the
statechart gives a product whose nodes are (state, stage); a walk of the product that reaches
stage n projects to a realizing walk. Every keystroke costs 1, so a breadth-first search
finds the minimum effort, and counting predecessors gives the number of tied shortest walks.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Iterator

from .model import CONTEXT_SWITCH, TRAVERSAL, Edge, Statechart
from .usecase import UseCase, holds, is_avoided, key_allowed, start_state, validate

Node = tuple[str, int]  # (statechart state, automaton stage)


class ProgressAutomaton:
    """Chain automaton: stage i advances to i+1 when a keystroke arrives at a state that
    satisfies task i+1. Stage n is accepting. One keystroke advances at most one stage."""

    def __init__(self, uc: UseCase, chart: Statechart):
        self.uc = uc
        self.chart = chart
        self.n = len(uc.tasks)

    @property
    def stages(self) -> range:
        return range(self.n + 1)

    @property
    def accepting(self) -> int:
        return self.n

    def step(self, stage: int, arrived_at: str) -> int:
        if stage < self.n and holds(self.uc.tasks[stage], arrived_at, self.chart):
            return stage + 1
        return stage


class Product:
    """The statechart and the automaton together, honouring `never` and `avoid`."""

    def __init__(self, chart: Statechart, uc: UseCase):
        validate(uc, chart)
        self.chart = chart
        self.uc = uc
        self.automaton = ProgressAutomaton(uc, chart)
        self.start: Node = (start_state(uc, chart), 0)

    def accepting(self, node: Node) -> bool:
        return node[1] == self.automaton.accepting

    def successors(self, node: Node) -> Iterator[tuple[Edge, Node]]:
        state, stage = node
        for e in self.chart.out(state):
            if not key_allowed(self.uc, e.key) or is_avoided(self.uc, e.dst, self.chart):
                continue
            yield e, (e.dst, self.automaton.step(stage, e.dst))


@dataclass
class Result:
    usecase: str
    realizable: bool
    effort: int | None = None
    traversal: int | None = None
    context_switch: int | None = None
    tied: int = 0
    walks: list[list[Edge]] = field(default_factory=list)

    @property
    def walk(self) -> list[Edge] | None:
        return self.walks[0] if self.walks else None


def split(chart: Statechart, walk: list[Edge]) -> tuple[int, int]:
    """(traversal, context-switch) keystrokes of a walk."""
    kinds = [chart.classify(e) for e in walk]
    return kinds.count(TRAVERSAL), kinds.count(CONTEXT_SWITCH)


def shortest(chart: Statechart, uc: UseCase, limit: int = 10) -> Result:
    """The effort of `uc` on `chart`, with up to `limit` of the tied shortest walks."""
    product = Product(chart, uc)
    start = product.start
    dist: dict[Node, int] = {start: 0}
    queue = deque([start])
    goal_dist: int | None = None
    while queue:
        node = queue.popleft()
        d = dist[node]
        if goal_dist is not None and d >= goal_dist:
            break
        for _, nxt in product.successors(node):
            if nxt not in dist:
                dist[nxt] = d + 1
                queue.append(nxt)
                if goal_dist is None and product.accepting(nxt):
                    goal_dist = d + 1
    if goal_dist is None:
        return Result(uc.name, realizable=False)

    # second pass over the shortest-path layers: count the walks into every node
    order = sorted((n for n, d in dist.items() if d <= goal_dist), key=lambda n: dist[n])
    count = {n: 0 for n in order}
    count[start] = 1
    for node in order:
        if dist[node] >= goal_dist:
            continue
        for _, nxt in product.successors(node):
            if dist.get(nxt) == dist[node] + 1:
                count[nxt] += count[node]
    goals = [n for n in order if dist[n] == goal_dist and product.accepting(n)]
    tied = sum(count[g] for g in goals)

    # nodes that lie on some shortest walk to a goal (backward closure), then list forward
    good: set[Node] = set(goals)
    for node in reversed(order):
        if node in good:
            continue
        if dist[node] < goal_dist and any(
            dist.get(nxt) == dist[node] + 1 and nxt in good for _, nxt in product.successors(node)
        ):
            good.add(node)

    walks: list[list[Edge]] = []

    def extend(node: Node, path: list[Edge]) -> None:
        if len(walks) >= limit:
            return
        if dist[node] == goal_dist:
            if product.accepting(node):
                walks.append(list(path))
            return
        for e, nxt in sorted(product.successors(node), key=lambda t: (t[0].key, t[0].dst)):
            if dist.get(nxt) == dist[node] + 1 and nxt in good:
                path.append(e)
                extend(nxt, path)
                path.pop()

    extend(start, [])
    traversal, switch = split(chart, walks[0])
    return Result(uc.name, True, goal_dist, traversal, switch, tied, walks)
