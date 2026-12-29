"""Hierarchical statechart of keyboard focus.

Implements the `statechart-model` spec of the define-core-system change.

Model file (JSON)
-----------------
{
  "name": "...",
  "contexts": {
    "<context>": {
      "states":      ["<state>", ...],       # basic states whose innermost context this is
      "parent":      "<context>",            # nested contexts only
      "initial":     "<state or context>",   # where focus lands on opening; default: first state in focus order
      "interaction": true,                   # false marks a region (header, filters); default true
      "ring":        true,                   # this context declares a focus order (Tab and Shift+Tab)
      "wrap":        true,                   # whether that order wraps at its ends; default true
      "order":       ["<state or child context>", ...]   # focus order; default: "states"
    }
  },
  "edges": [ {"from": "<state>", "key": "Enter", "to": "<state or context>"} ],
  "exits": [ {"context": "<context>", "key": "Esc", "to": "<state or context>"} ]
}

A destination that names a context means the initial state of that context. Identifiers
(states and contexts) are unique across the model; JSON numbers are read as text.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

TRAVERSAL = "traversal"
CONTEXT_SWITCH = "context-switch"

TAB = "Tab"
SHIFT_TAB = "Shift+Tab"

_CONTEXT_FIELDS = {"states", "parent", "initial", "interaction", "ring", "wrap", "order"}


class ModelError(ValueError):
    """The model file is not a valid statechart."""


@dataclass(frozen=True)
class Edge:
    """A keyboard transition: pressing `key` on `src` moves focus to `dst`."""

    src: str
    key: str
    dst: str


@dataclass
class Context:
    name: str
    parent: str | None
    states: list[str]
    order: list[str] | None
    initial: str | None
    interaction: bool
    ring: bool
    wrap: bool


def _ident(value: Any, what: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ModelError(f"{what}: identifiers must be text or whole numbers, got {value!r}")
    return str(value)


class Statechart:
    """A hierarchical statechart of keyboard focus, flattened to a labelled graph."""

    def __init__(self, name: str, contexts: dict[str, Context], edges: list[Edge], states: list[str]):
        self.name = name
        self.contexts = contexts
        self.edges = edges
        self.states = states
        self._out: dict[str, list[Edge]] = {s: [] for s in states}
        for e in edges:
            self._out[e.src].append(e)
        self._ctx_of: dict[str, str] = {s: c.name for c in contexts.values() for s in c.states}
        self._initial: dict[str, str] = {}

    # ------------------------------------------------------------------ loading

    @classmethod
    def load(cls, path: str | Path) -> "Statechart":
        with open(path, encoding="utf-8") as fh:
            return cls.from_dict(json.load(fh))

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Statechart":
        contexts, states = cls._read_contexts(data)
        chart = cls(str(data.get("name", "model")), contexts, [], states)
        chart._check_hierarchy()
        chart._resolve_initials()
        chart._build_edges(data)
        return chart

    @staticmethod
    def _read_contexts(data: dict[str, Any]) -> tuple[dict[str, Context], list[str]]:
        raw = data.get("contexts")
        if not isinstance(raw, dict) or not raw:
            raise ModelError("the model needs a non-empty 'contexts' object")
        contexts: dict[str, Context] = {}
        states: list[str] = []
        owner: dict[str, str] = {}
        for key, spec in raw.items():
            name = _ident(key, "context")
            if not isinstance(spec, dict):
                raise ModelError(f"context {name}: expected an object")
            unknown = set(spec) - _CONTEXT_FIELDS
            if unknown:
                raise ModelError(f"context {name}: unknown field(s) {sorted(unknown)}")
            own = [_ident(s, f"context {name}") for s in spec.get("states", [])]
            for s in own:
                if s in owner:
                    raise ModelError(
                        f"state {s} belongs to more than one context ({owner[s]} and {name}); "
                        "a state has exactly one innermost context"
                    )
                owner[s] = name
                states.append(s)
            parent = spec.get("parent")
            order = spec.get("order")
            initial = spec.get("initial")
            contexts[name] = Context(
                name=name,
                parent=None if parent is None else _ident(parent, f"context {name} parent"),
                states=own,
                order=None if order is None else [_ident(o, f"context {name} order") for o in order],
                initial=None if initial is None else _ident(initial, f"context {name} initial"),
                interaction=bool(spec.get("interaction", True)),
                ring=bool(spec.get("ring", False)),
                wrap=bool(spec.get("wrap", True)),
            )
        for s in states:
            if s in contexts:
                raise ModelError(f"identifier {s} is used for both a state and a context")
        return contexts, states

    def _check_hierarchy(self) -> None:
        for c in self.contexts.values():
            if c.parent is not None and c.parent not in self.contexts:
                raise ModelError(f"context {c.name}: unknown parent {c.parent}")
        for c in self.contexts.values():
            seen = {c.name}
            p = c.parent
            while p is not None:
                if p in seen:
                    raise ModelError(f"context {c.name}: the parent chain loops")
                seen.add(p)
                p = self.contexts[p].parent
        for c in self.contexts.values():
            if c.order is None:
                continue
            for item in c.order:
                if item in c.states:
                    continue
                if item in self.contexts and self.contexts[item].parent == c.name:
                    continue
                raise ModelError(
                    f"context {c.name}: '{item}' in its focus order is neither one of its states "
                    "nor one of its nested contexts"
                )

    # -------------------------------------------------------------- focus order

    def children(self, ctx: str) -> list[str]:
        return [c.name for c in self.contexts.values() if c.parent == ctx]

    def focus_order(self, ctx: str) -> list[str]:
        """The states of a context in focus order, with listed nested contexts spliced in."""
        c = self.contexts[ctx]
        if c.order is None:
            return list(c.states)
        out: list[str] = []
        for item in c.order:
            if item in self.contexts:
                out.extend(self.focus_order(item))
            else:
                out.append(item)
        return out

    def _spliced(self) -> set[str]:
        """Contexts listed in the focus order of their parent; the parent decides their Tab edges."""
        return {
            item
            for c in self.contexts.values()
            if c.order is not None
            for item in c.order
            if item in self.contexts
        }

    def _first_state(self, ctx: str) -> str:
        order = self.focus_order(ctx)
        if not order:
            raise ModelError(f"context {ctx} has no states to focus")
        return order[0]

    def _resolve_initials(self) -> None:
        for c in self.contexts.values():
            target = c.initial
            if target is None:
                self._initial[c.name] = self._first_state(c.name)
            elif target in self.contexts:
                if target != c.name and c.name not in self.ancestors(target):
                    raise ModelError(f"context {c.name}: initial context {target} is not nested in it")
                self._initial[c.name] = self._first_state(target)
            elif target in self._ctx_of:
                if not self.in_context(target, c.name):
                    raise ModelError(f"context {c.name}: initial state {target} is not inside it")
                self._initial[c.name] = target
            else:
                raise ModelError(f"context {c.name}: unknown initial state or context {target}")

    # ----------------------------------------------------------------- queries

    def initial_state(self, ctx: str) -> str:
        return self._initial[ctx]

    def context_of(self, state: str) -> str:
        """The innermost context of a basic state."""
        return self._ctx_of[state]

    def ancestors(self, ctx: str) -> list[str]:
        """The enclosing contexts of a context, nearest first."""
        out: list[str] = []
        p = self.contexts[ctx].parent
        while p is not None:
            out.append(p)
            p = self.contexts[p].parent
        return out

    def chain(self, state: str) -> list[str]:
        """The innermost context of a state and all its ancestors, innermost first."""
        ctx = self._ctx_of[state]
        return [ctx, *self.ancestors(ctx)]

    def in_context(self, state: str, ctx: str) -> bool:
        return ctx in self.chain(state)

    def members(self, ctx: str) -> list[str]:
        return [s for s in self.states if self.in_context(s, ctx)]

    def interaction_context(self, state: str) -> str:
        """The innermost enclosing interaction context (regions do not count)."""
        chain = self.chain(state)
        for name in chain:
            if self.contexts[name].interaction:
                return name
        return chain[-1]

    def out(self, state: str) -> list[Edge]:
        return self._out[state]

    def resolve(self, name: str) -> str:
        """A state stays itself; a context means its initial state."""
        if name in self._ctx_of:
            return name
        if name in self.contexts:
            return self._initial[name]
        raise ModelError(f"unknown state or context {name}")

    def classify(self, edge: Edge) -> str:
        """Traversal if the interaction context is unchanged, otherwise context-switch."""
        if self.interaction_context(edge.src) == self.interaction_context(edge.dst):
            return TRAVERSAL
        return CONTEXT_SWITCH

    # ------------------------------------------------------------------- edges

    def _build_edges(self, data: dict[str, Any]) -> None:
        table: dict[tuple[str, str], str] = {}

        def add(src: str, key: str, dst: str, origin: str) -> None:
            old = table.get((src, key))
            if old is not None and old != dst:
                raise ModelError(
                    f"nondeterministic model: {key} on state {src} leads to both {old} and {dst} ({origin})"
                )
            table[(src, key)] = dst

        # Tab and Shift+Tab from the focus orders
        spliced = self._spliced()
        for c in self.contexts.values():
            if not c.ring or c.name in spliced:
                continue
            order = self.focus_order(c.name)
            n = len(order)
            for i, s in enumerate(order):
                nxt = i + 1 if i + 1 < n else (0 if c.wrap else None)
                prv = i - 1 if i > 0 else (n - 1 if c.wrap else None)
                if nxt is not None and order[nxt] != s:
                    add(s, TAB, order[nxt], f"focus order of {c.name}")
                if prv is not None and order[prv] != s:
                    add(s, SHIFT_TAB, order[prv], f"focus order of {c.name}")

        # transitions declared on single states
        for i, e in enumerate(data.get("edges", [])):
            src = _ident(e.get("from"), f"edge {i} 'from'")
            if src not in self._ctx_of:
                raise ModelError(f"edge {i}: unknown state {src}")
            key = e.get("key")
            if not isinstance(key, str) or not key:
                raise ModelError(f"edge {i}: missing key")
            add(src, key, self._destination(_ident(e.get("to"), f"edge {i} 'to'"), f"edge {i}"), f"edge {i}")

        # exits declared on contexts: every state of the subtree, innermost declaration wins
        exits: dict[str, dict[str, str]] = {}
        for i, x in enumerate(data.get("exits", [])):
            ctx = _ident(x.get("context"), f"exit {i} 'context'")
            if ctx not in self.contexts:
                raise ModelError(f"exit {i}: unknown context {ctx}")
            key = x.get("key")
            if not isinstance(key, str) or not key:
                raise ModelError(f"exit {i}: missing key")
            dst = self._destination(_ident(x.get("to"), f"exit {i} 'to'"), f"exit {i}")
            if exits.setdefault(ctx, {}).get(key, dst) != dst:
                raise ModelError(f"context {ctx} declares two different exits for {key}")
            exits[ctx][key] = dst
        for s in self.states:
            decided: dict[str, str] = {}
            for ctx in self.chain(s):
                for key, dst in exits.get(ctx, {}).items():
                    decided.setdefault(key, dst)
            for key, dst in decided.items():
                add(s, key, dst, "context exit")

        self.edges = [Edge(s, k, d) for (s, k), d in table.items()]
        self._out = {s: [] for s in self.states}
        for e in self.edges:
            self._out[e.src].append(e)

    def _destination(self, name: str, where: str) -> str:
        if name in self._ctx_of:
            return name
        if name in self.contexts:
            return self._initial[name]
        raise ModelError(f"{where}: unknown state or context {name}")
