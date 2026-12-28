## ADDED Requirements

### Requirement: Use case structure
A use case SHALL have a name, a start, and an ordered list of one or more tasks.

#### Scenario: Well-formed use case
- **WHEN** a use case has a name, a start and two tasks
- **THEN** it SHALL be accepted

#### Scenario: No tasks
- **WHEN** a use case has no tasks
- **THEN** it SHALL be rejected with an error

### Requirement: Start
The start SHALL be a state or a context. A context SHALL mean its initial state, and every walk SHALL begin there.

#### Scenario: Start given as a context
- **WHEN** a use case says `start S1` and S1 has initial state 1
- **THEN** every walk SHALL begin at state 1

#### Scenario: Start given as a state
- **WHEN** a use case says `start 7`
- **THEN** every walk SHALL begin at state 7

### Requirement: Tasks are milestones
Each task SHALL state only a postcondition: `in <context>`, `at <state>`, or both. A task SHALL NOT prescribe a route or keystrokes.

#### Scenario: Declarative task
- **WHEN** a task is written `in S4`
- **THEN** it SHALL be satisfied by any state of context S4, however focus got there

#### Scenario: Context and state together
- **WHEN** a task is written `in S6 at 17`
- **THEN** it SHALL be satisfied only by state 17, and only if 17 belongs to S6

### Requirement: Targets
A task SHALL be able to target a basic state, a composite state, or a nested composite state.

#### Scenario: Composite target
- **WHEN** a task is written `in S2` and S2 is nested in S1
- **THEN** any state of S2 SHALL satisfy it

### Requirement: Membership follows the hierarchy
A state SHALL satisfy `in X` when X is its innermost context or any ancestor of it.

#### Scenario: Inside a nested context
- **WHEN** focus is on state 5 inside the dropdown S2, which is nested in Home S1
- **THEN** `in S2` and `in S1` SHALL both hold, but `in S3` SHALL NOT

### Requirement: Temporal ordering
Tasks SHALL be completed in their written order.

#### Scenario: Out-of-order visit
- **WHEN** the walk reaches the postcondition of task 2 before task 1 is complete
- **THEN** task 2 SHALL NOT count as completed

### Requirement: Task completion
A task SHALL complete when a keystroke moves focus to a state that satisfies its postcondition while all earlier tasks are complete. The start state SHALL NOT complete any task, and at most one task SHALL complete per keystroke.

#### Scenario: Start already satisfies the first task
- **WHEN** a use case starts at Home and its first task is `in Home`
- **THEN** the task SHALL NOT be complete at the start, and SHALL complete on the first keystroke that moves focus to a state of Home

#### Scenario: Completion on arrival
- **WHEN** a keystroke moves focus to a state satisfying the next task
- **THEN** that task SHALL be complete from that keystroke onward

### Requirement: Realization
A walk SHALL realize a use case exactly when it starts at the start, completes every task in order, and respects every restriction. A use case MAY be realized by many walks, and each is a way of carrying it out. A walk that does not satisfy the specification SHALL NOT realize the use case, even if it reaches the same final state.

#### Scenario: Reaching the goal is not enough
- **WHEN** a walk ends at the final state but skipped a required task
- **THEN** it SHALL NOT realize the use case

#### Scenario: Many realizing walks
- **WHEN** two different walks both complete task 1 and then task 2
- **THEN** both SHALL realize the use case

### Requirement: Optional restrictions
A use case MAY forbid keys with `never KEY` and MAY forbid contexts or states with `avoid X`. A realizing walk SHALL respect every restriction.

#### Scenario: Forbidden key
- **WHEN** a use case says `never Esc`
- **THEN** no transition on Esc SHALL appear in any realizing walk

#### Scenario: Forbidden context
- **WHEN** a use case says `avoid S5`
- **THEN** focus SHALL NOT move to any state of S5 in any realizing walk

### Requirement: Textual notation
A use case SHALL be writable as plain text: a `usecase NAME` line, a `start X` line, one `Tn: in C at S` line per task in order, optional `never` and `avoid` lines, and `#` starting a comment.

#### Scenario: Reading a use case file
- **WHEN** the text `usecase Find`, `start S1`, `T1: in S4`, `T2: in S6 at 17` is read
- **THEN** the system SHALL produce a use case named Find that starts in S1 with two ordered tasks

### Requirement: Validation
A use case that names an unknown state or context SHALL be rejected with an error naming the unknown identifier.

#### Scenario: Unknown context
- **WHEN** a task says `in S9` and the model has no context S9
- **THEN** the use case SHALL be rejected and the error SHALL name S9
