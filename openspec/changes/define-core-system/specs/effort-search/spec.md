## ADDED Requirements

### Requirement: Compilation to a progress automaton
A use case with n tasks SHALL be compiled to a chain automaton with stages 0 to n, where stage i advances to stage i+1 on a keystroke that arrives at a state satisfying the postcondition of task i+1. Stage n SHALL be the accepting stage.

#### Scenario: Three tasks
- **WHEN** a use case has three tasks
- **THEN** the automaton SHALL have stages 0, 1, 2 and 3, and stage 3 SHALL be accepting

### Requirement: Applying the constraint to the model
The automaton SHALL be applied to the statechart by a product construction whose states are pairs of a statechart state and an automaton stage. The walks of the product that reach the accepting stage SHALL be exactly the realizing walks.

#### Scenario: Product walk
- **WHEN** a walk in the product starts at (start, stage 0) and reaches stage n
- **THEN** its projection onto the statechart SHALL be a realizing walk

### Requirement: Shortest realizing walk
The effort of a use case SHALL be the length of its shortest realizing walk, and a shortest realizing walk SHALL be returned as the candidate solution. Revisiting states SHALL be allowed. The walk SHALL end at the keystroke that completes the last task.

#### Scenario: Detour required
- **WHEN** a later task can only be reached by leaving a context and re-entering it
- **THEN** the returned walk SHALL include the detour

#### Scenario: The walk stops at the last task
- **WHEN** the keystroke that completes the last task has been made
- **THEN** the walk SHALL end there and later keystrokes SHALL NOT count towards the effort

### Requirement: Effort is per use case, not per target
Effort SHALL be computed over the whole task sequence, never as the distance to the final state alone.

#### Scenario: Shortcut skips a task
- **WHEN** a direct route from the start to the final state bypasses a required intermediate task
- **THEN** that route SHALL NOT be a realizing walk and SHALL NOT determine the effort

### Requirement: Expert-user assumption
Effort SHALL be the minimum over all realizing walks, assuming a user who knows the shortest route. Search time and errors SHALL NOT be modelled.

#### Scenario: Several routes
- **WHEN** two realizing walks differ in length
- **THEN** the effort SHALL be the length of the shorter one

### Requirement: One stage per keystroke
A single keystroke SHALL advance the automaton by at most one stage.

#### Scenario: One state satisfies two tasks
- **WHEN** a keystroke arrives at a state that satisfies the postconditions of task 2 and task 3 while the automaton is at stage 1
- **THEN** only task 2 SHALL complete on that keystroke

### Requirement: Effort breakdown
The result SHALL report total effort as traversal keystrokes plus context-switch keystrokes.

#### Scenario: Breakdown of a walk
- **WHEN** a shortest realizing walk has 6 traversal edges and 8 context-switch edges
- **THEN** the effort SHALL be reported as 14, made of traversal 6 and context-switch 8

### Requirement: Unrealizable use cases
If no walk completes all tasks, the system SHALL report the use case as unrealizable and SHALL NOT return a walk.

#### Scenario: Forbidden key makes the goal unreachable
- **WHEN** the only route into the goal context needs a key listed in `never`
- **THEN** the result SHALL be unrealizable

### Requirement: Tied walks
The result SHALL report how many distinct shortest realizing walks tie for the minimum, and SHALL be able to list them, up to a limit.

#### Scenario: Two equal routes round a ring
- **WHEN** moving two steps forward with Tab and two steps back with Shift+Tab reach the same state in a four-state ring
- **THEN** both walks SHALL be counted among the tied shortest walks and both SHALL be listable

### Requirement: Command-line use
The system SHALL provide a command that takes a model file and a use case file and prints the effort, its traversal and context-switch parts, the number of tied shortest walks and one shortest walk, or reports that the use case is unrealizable.

#### Scenario: Realizable use case
- **WHEN** the command is run on a model file and a use case file that has a realizing walk
- **THEN** it SHALL print the effort split into traversal and context-switch, the number of tied shortest walks, and one shortest walk with each step shown as source, key and destination

#### Scenario: Unrealizable use case
- **WHEN** no realizing walk exists
- **THEN** it SHALL say that the use case is unrealizable and SHALL print no walk
