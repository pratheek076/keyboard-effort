## Why

Keyboard usability of a user interface is usually judged by manual inspection,
or by the distance to a single target state. Neither shows how hard a real task
is: a shortcut to the target can exist while the meaningful use case still needs
several steps in a required order. We want a reproducible, quantitative measure:
the minimum number of keystrokes an expert user needs to realize a navigational
use case on a hierarchical statechart of keyboard focus.

## What Changes

- Introduce a hierarchical statechart model of keyboard focus: basic states are
  focusable elements, composite states are contexts (nested dropdowns and
  dialogs, or whole pages).
- Introduce a declarative use-case language: an ordered sequence of tasks, each
  a milestone, never a route.
- Introduce the effort computation: compile the use case to a progress
  automaton, apply it to the statechart by a product construction, and return
  the shortest realizing walk with its traversal and context-switch effort.

## Capabilities

### New Capabilities

- `statechart-model`: structure, nesting, edge classification and file format of the keyboard-focus statechart
- `usecase-language`: how a navigational use case is written and what its tasks mean
- `effort-search`: compilation, realizing walks, shortest walk, effort breakdown, unrealizable use cases

### Modified Capabilities

None.

## Impact

New Python package, standard library only, with pytest tests.

Out of scope for now: actuational use cases (guards on transitions, state
variables, application data), model checking, and extracting statecharts from
real websites.
