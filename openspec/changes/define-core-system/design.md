## Context

A research prototype for a master's thesis. It measures how many keystrokes an
expert user needs to realize a navigational use case on a statechart of keyboard
focus, so that two designs of an interface can be compared.

## Terms

- **Use case**: an ordered sequence of tasks that a user completes, in a meaningful order, to achieve a goal. It is realized by any walk that satisfies its specification.
- **Task**: a milestone stated as a postcondition (`in` a context, `at` a state). It says what must hold, never how to get there.
- **Actuation**: pressing the key that triggers an element. It is not a third effort: it counts as context-switch when it changes the interaction context, and as traversal when it does not (a skip link).
- **Traversal effort**: keystrokes that move focus within one interaction context.
- **Context-switch effort**: keystrokes that change the interaction context, either by entering one (actuating an element that opens a nested dropdown or dialog, or a new page) or by leaving one (Esc, a Close button, going back). Each such keystroke costs 1.
- **Realizing walk**: a walk that satisfies the use case specification. The shortest one gives the effort.
- **Navigational use case**: one that does not change application data, so the keyboard navigation graph stays fixed.

## Decisions

- The effort of a navigational use case has exactly two components, traversal effort and context-switch effort. Every keystroke of a walk belongs to exactly one of them.
- Every keystroke weighs 1. Weighted keys are not part of these specs.
- The user is an expert who takes the shortest realizing walk. Search time and errors are not modelled.
- The walk begins at the start state, which is the initial state we start from. A task completes only when a keystroke arrives at a state that satisfies it, so the start state completes nothing, and one keystroke completes at most one task.
- Edges are classified by their effect on the interaction context, not by their key. A skip link is therefore traversal.
- A use case is a set of ordered milestones, never a route.
- Tasks have postconditions only. What must be true before a task is given by the task before it.

## Out of scope

- Actuational use cases (guards on transitions, state variables, application data).
- Sequencing operators other than "then" (any order, choice, optional tasks). Any-order tasks make the search much harder, and are left for later.
- Model checking. Graph search on the product of statechart and automaton is the method.
- Extracting a statechart from a real website.
