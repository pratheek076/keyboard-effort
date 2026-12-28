## ADDED Requirements

### Requirement: Evaluating a set of use cases
The system SHALL evaluate a set of use cases on one model and SHALL report, for each use case, its effort, its traversal effort, its context-switch effort and the number of tied shortest walks.

#### Scenario: Three use cases
- **WHEN** three use cases are evaluated on one model
- **THEN** the report SHALL have one row per use case with effort, traversal, context-switch and tied walks

#### Scenario: Unrealizable use case in the set
- **WHEN** one use case of the set is unrealizable on the model
- **THEN** its row SHALL say unrealizable, and the other rows SHALL be reported as usual

### Requirement: Summary over the set
The report SHALL give the mean effort over the use cases that are realizable on the model, and SHALL state how many use cases were realizable.

#### Scenario: Mean
- **WHEN** three use cases are realizable with efforts 4, 10 and 16
- **THEN** the mean effort SHALL be reported as 10 over 3 realizable use cases

### Requirement: Comparing two designs
Given two models of the same interface and one set of use cases, the system SHALL evaluate the set on both and SHALL report, for each use case, the effort in each model and the change from the first to the second.

#### Scenario: Change per use case
- **WHEN** a use case has effort 10 in the first model and 7 in the second
- **THEN** the report SHALL show 10, 7 and a change of -3

#### Scenario: Unrealizable in one design
- **WHEN** a use case is realizable in only one of the two models
- **THEN** the report SHALL show that use case's effort in the model where it is realizable, mark it unrealizable in the other, and give no change value

### Requirement: Comparable mean
The mean effort reported for a comparison SHALL be taken over the use cases that are realizable in both models, so that both means describe the same set.

#### Scenario: One use case excluded
- **WHEN** one of four use cases is unrealizable in the second model
- **THEN** both means SHALL be computed over the other three, and the report SHALL say that one use case was excluded
