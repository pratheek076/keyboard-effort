## ADDED Requirements

### Requirement: IIIT-B example statechart
The example SHALL model the IIIT-B pages as six contexts: S1 Home with states 1, 2, 3; S2 People dropdown with states 4, 5, 6, nested in S1; S3 MS by Research with states 7, 8, 9, 10; S4 Student Details with states 14, 15, 16; S5 Faculty with states 11, 12, 13; S6 Faculty Details with states 17, 18.

#### Scenario: Nesting
- **WHEN** the example model is loaded
- **THEN** S2 SHALL be a child of S1, and S1, S3, S4, S5 and S6 SHALL be top-level

#### Scenario: Size
- **WHEN** the example model is loaded
- **THEN** it SHALL contain 18 states, 6 contexts and 57 transitions
- **AND** the 57 transitions SHALL be 36 Tab and Shift+Tab transitions (6 in S1, 6 in S2, 8 in S3, 6 in S4, 6 in S5, 4 in S6), 6 Enter transitions and 15 Esc transitions (one for each state of S2 to S6)

### Requirement: Example transitions
Within each context Tab and Shift+Tab SHALL cycle through its states. Enter SHALL open: S2 from state 2, S5 from state 4, S3 from state 5, S4 from state 9, S6 from state 12, and S3 from state 15. Esc SHALL leave a context: S2 to state 2, S3 to S1, S4 to S3, S5 to S1, S6 to S5.

#### Scenario: Dropdown is nested
- **WHEN** Enter is pressed on state 2
- **THEN** focus SHALL move to state 4 in S2, which is inside S1, and the transition SHALL be a context-switch

#### Scenario: Link opens a page
- **WHEN** Enter is pressed on state 5
- **THEN** focus SHALL move to state 7 in S3, a different page, and the transition SHALL be a context-switch

#### Scenario: Esc from the dropdown
- **WHEN** Esc is pressed on any state of S2
- **THEN** focus SHALL return to state 2

### Requirement: Reference use case FindSupervisorDetails
The use case that starts at state 1 with task 1 `in S4` (Student Details) and task 2 `in S6 at 17` (Faculty Details) SHALL have effort 14, made of 6 traversal and 8 context-switch keystrokes, with two tied shortest walks.

#### Scenario: Expected walks
- **WHEN** the use case is solved on the example model
- **THEN** one shortest walk SHALL be 1 -Tab-> 2 -Enter-> 4 -Tab-> 5 -Enter-> 7 -Tab-> 8 -Tab-> 9 -Enter-> 14 -Esc-> 7 -Esc-> 1 -Tab-> 2 -Enter-> 4 -Enter-> 11 -Tab-> 12 -Enter-> 17
- **AND** the other SHALL replace the two Tab steps from 7 by 7 -Shift+Tab-> 10 -Shift+Tab-> 9

#### Scenario: What the context-switch keystrokes are
- **WHEN** the 8 context-switch keystrokes of a shortest walk are listed
- **THEN** 6 SHALL be Enter keystrokes that enter a context (2 to 4, 5 to 7, 9 to 14, 2 to 4, 4 to 11, 12 to 17) and 2 SHALL be Esc keystrokes that leave one (14 to 7, 7 to 1)

#### Scenario: Seven-task version
- **WHEN** the same journey is written as seven tasks (in S2 at 4, in S3 at 7, in S4 at 14, in S1 at 1, in S2 at 4, in S5 at 11, in S6 at 17)
- **THEN** the effort SHALL again be 14 with traversal 6 and context-switch 8

### Requirement: Reference use case DirectToFaculty
The use case that starts at state 1 with the single task `in S6 at 17` SHALL have effort 5, made of 2 traversal and 3 context-switch keystrokes, with one shortest walk.

#### Scenario: Shortcut is cheaper but a different use case
- **WHEN** the use case is solved on the example model
- **THEN** the shortest walk SHALL be 1 -Tab-> 2 -Enter-> 4 -Enter-> 11 -Tab-> 12 -Enter-> 17, which skips Student Details and therefore does NOT realize FindSupervisorDetails

### Requirement: Reference use case without Esc
The use case FindSupervisorDetails with the restriction `never Esc` SHALL be unrealizable.

#### Scenario: Student Details can only be left with Esc
- **WHEN** the use case is solved with `never Esc`
- **THEN** the result SHALL be unrealizable, because the only transitions out of S4 are Esc and Enter on state 15 back to S3, and no route from S3 reaches S6 without first leaving through Esc

### Requirement: Example files
The example SHALL be provided as a model file and one text file per reference use case under `examples/iiitb/`.

#### Scenario: Files present
- **WHEN** the repository is checked out
- **THEN** `examples/iiitb/model.json` and the four use case files SHALL exist
