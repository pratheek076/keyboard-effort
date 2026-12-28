## ADDED Requirements

### Requirement: Hierarchical structure
The model SHALL consist of basic states (focusable elements) grouped into composite states (contexts). Contexts MAY nest.

#### Scenario: Nested context
- **WHEN** a context contains a sub-context
- **THEN** every state of the sub-context SHALL also belong to the parent context

#### Scenario: Innermost context
- **WHEN** a model is loaded
- **THEN** every basic state SHALL have exactly one innermost context

### Requirement: Identifiers
Every state and every context SHALL have an identifier that is unique across the whole model, so that a name used in a use case refers to exactly one state or context.

#### Scenario: Same name twice
- **WHEN** a model uses the same identifier for a state and for a context
- **THEN** loading SHALL fail with an error naming the identifier

### Requirement: Nested contexts and pages
A keystroke on a basic state SHALL do one of: move focus to another state of the same context; enter a nested context opening within the current context (a dropdown or modal), which is a child of the current composite state; open another page, which is a different top-level composite state with its own initial state; or leave the current context for another one (the state that opened it, an enclosing context, or another page).

#### Scenario: Dropdown opens as a nested context
- **WHEN** Enter on state 2 of Home opens the People dropdown
- **THEN** the dropdown (S2) SHALL be a child of Home (S1) and the transition SHALL be a context-switch

#### Scenario: Link navigates to a new page
- **WHEN** Enter on state 5 of the dropdown leads to the MS by Research page
- **THEN** the destination (S3) SHALL be a top-level composite state, not a child of Home, and the transition SHALL be a context-switch

#### Scenario: Dismissing a nested context
- **WHEN** a nested dropdown or dialog is dismissed
- **THEN** focus SHALL return to the state that opened it (Esc in S2 returns to state 2)

### Requirement: Keyboard transitions
Every transition SHALL be a triple of source state, key and destination, where the destination is either a state or a context, and a context means its initial state. The model SHALL be deterministic. A key with no transition from the current state SHALL leave focus unchanged and SHALL NOT be part of any walk.

#### Scenario: Destination is a context
- **WHEN** a transition (4, Enter, S5) is declared
- **THEN** pressing Enter on state 4 SHALL move focus to the initial state of S5

#### Scenario: Destination is a state
- **WHEN** a transition (minicart.close, Enter, product.addtocart) is declared
- **THEN** pressing Enter on minicart.close SHALL move focus to product.addtocart

#### Scenario: Key without a transition
- **WHEN** a key is pressed on a state that has no transition for it
- **THEN** focus SHALL stay where it is and no edge SHALL be counted

#### Scenario: Nondeterministic model
- **WHEN** two transitions share a source and key but differ in destination
- **THEN** loading the model SHALL fail with an error

### Requirement: Initial state
Each context SHALL have an initial state, where focus lands when the context is opened. The initial state MAY be given as a nested context, meaning the first state of that nested context in focus order.

#### Scenario: Page opens at its first element
- **WHEN** a page whose initial state is its Header region is opened
- **THEN** focus SHALL be on the first element of the Header

#### Scenario: Plain context
- **WHEN** S3 with states 7, 8, 9, 10 and initial state 7 is opened
- **THEN** focus SHALL be on state 7

### Requirement: Focus order
Tab and Shift+Tab SHALL move focus forward and backward through the focus order of a context. A focus order lists states and MAY list nested contexts. When it lists a nested context, that context's states are spliced into the order at that point, and the listing context alone decides the Tab and Shift+Tab transitions among them.

#### Scenario: Shift+Tab goes backwards
- **WHEN** focus is on state 7, the first state of wrapping context S3 with states 7, 8, 9, 10, and Shift+Tab is pressed
- **THEN** focus SHALL move to state 10

#### Scenario: Order spans regions
- **WHEN** a page's order lists its Header, Main and Footer regions and focus is on the last Header element
- **THEN** Tab SHALL move focus to the first Main element

#### Scenario: Nested context not listed by its parent
- **WHEN** the order of S1 lists states 1, 2 and 3 only, and the nested S2 has its own order 4, 5, 6
- **THEN** Tab inside S2 SHALL follow 4, 5, 6, and Tab inside S1 SHALL never move focus into S2

### Requirement: Wrapping
A focus order SHALL wrap by default, so Tab on the last state moves to the first and Shift+Tab on the first moves to the last. A context declared non-wrapping SHALL NOT wrap, and Tab on its last state and Shift+Tab on its first state SHALL do nothing.

#### Scenario: Wrapping order
- **WHEN** focus is on the last state of a wrapping context and Tab is pressed
- **THEN** focus SHALL move to the first state of that context

#### Scenario: Non-wrapping end
- **WHEN** focus is on the last element of a non-wrapping page and Tab is pressed
- **THEN** focus SHALL stay where it is

### Requirement: Interaction contexts and regions
Each context SHALL be either an interaction context (page, dialog, menu) or a region (header, filters). A context SHALL be an interaction context unless it is declared a region. The interaction context of a state SHALL be its innermost enclosing interaction context.

#### Scenario: Region change is not a context switch
- **WHEN** focus moves between two regions of the same page
- **THEN** the interaction context SHALL be considered unchanged

#### Scenario: Interaction is the default
- **WHEN** a context is not declared a region
- **THEN** it SHALL be treated as an interaction context

#### Scenario: Nested interaction context
- **WHEN** focus is on state 5 inside the dropdown S2, which is nested in Home S1
- **THEN** the interaction context of state 5 SHALL be S2, not S1

### Requirement: Context exit
A context MAY declare an exit key with a destination. The exit SHALL apply to every state of the context, including the states of its nested contexts. When several enclosing contexts declare the same exit key, the innermost one SHALL apply.

#### Scenario: Exit applies to every state
- **WHEN** S3 declares Esc with destination S1 and focus is on state 8 of S3
- **THEN** Esc SHALL move focus to the initial state of S1

#### Scenario: Innermost exit wins
- **WHEN** both S2 and its parent S1 declare Esc and focus is on state 5 of S2
- **THEN** Esc SHALL use the exit declared by S2

### Requirement: Edge classification
Every transition SHALL belong to exactly one of two classes, traversal or context-switch, decided by its effect on the interaction context and not by its key. It SHALL be traversal when the interaction context of the source and of the destination are the same, whatever the key (Tab, Shift+Tab, arrows, or Enter on a skip link). It SHALL be context-switch when the interaction context changes, whether the keystroke enters a nested context or a new page, or leaves one.

#### Scenario: Tab within a page
- **WHEN** Tab moves focus between two states of the same interaction context
- **THEN** the transition SHALL be classified as traversal

#### Scenario: Skip link
- **WHEN** Enter on a skip link moves focus from the header region to the main region of the same page
- **THEN** the transition SHALL be classified as traversal

#### Scenario: Enter opens a dropdown or a new page
- **WHEN** Enter changes the interaction context
- **THEN** the transition SHALL be classified as context-switch

#### Scenario: Leaving a page
- **WHEN** Esc moves focus from state 8 of the page S3 to state 1 of the page S1
- **THEN** the transition SHALL be classified as context-switch

#### Scenario: Closing a dialog
- **WHEN** Enter on minicart.close returns focus to product.addtocart
- **THEN** the transition SHALL be classified as context-switch

#### Scenario: Leaving a nested context
- **WHEN** Esc moves focus from state 5 of S2 to state 2 of S1
- **THEN** the transition SHALL be classified as context-switch

### Requirement: Model file
A model SHALL be loadable from a JSON file that lists each context with its states, parent, initial state, interaction flag, focus order and wrap flag, the transitions between states and contexts (source, key, destination), and the exit key and destination of each context that declares one.

#### Scenario: Loading a valid model file
- **WHEN** a model file in this format is loaded
- **THEN** the system SHALL build the statechart with all its contexts, states and transitions

#### Scenario: Unknown reference
- **WHEN** a transition names a state or context that the file does not define
- **THEN** loading SHALL fail with an error naming the unknown identifier
