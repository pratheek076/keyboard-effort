## Context

The example comes from a hand-drawn sketch. Numbers are basic states (focusable
elements). Boxes are contexts. The People dropdown is drawn inside Home, so it is
a nested context. The other boxes are separate pages.

| Context | Meaning | States |
|---|---|---|
| S1 | Home | 1, 2, 3 |
| S2 | People dropdown, nested in S1 | 4 (Faculty), 5 (MS by Research), 6 (PhD) |
| S3 | MS by Research page | 7, 8, 9, 10 |
| S4 | Student Details page | 14, 15, 16 |
| S5 | Faculty page | 11, 12, 13 |
| S6 | Faculty Details page | 17, 18 |

## Decisions

- Every context is a Tab ring: Tab and Shift+Tab cycle through its states in numeric order within the context.
- Enter on a state that opens something is a context-switch: 2 opens S2 (nested), 4 opens S5, 5 opens S3, 9 opens S4, 12 opens S6, 15 opens S3.
- Esc leaves a context. From the nested S2 it returns to the state that opened it (2). In this example, Esc from a page always lands on a fixed page, whichever way the user arrived: S3 to S1 (state 1), S4 to S3 (state 7), S5 to S1 (state 1), S6 to S5 (state 11).
- Enter on state 15 of Student Details opens MS by Research. This is how the two arrows between those boxes in the sketch are read: one is Esc, the other is this link.
- All keystrokes weigh 1.
- Esc from the Faculty page (S5) lands on Home (S1), not on the dropdown. This was confirmed by the author. If it ever changes, the model file and the expected results below must be rechecked.
- The model file is JSON in the format of the `statechart-model` spec. Use case files use the textual notation of the `usecase-language` spec.

## Hand check of the reference use case

FindSupervisorDetails, from state 1:
Tab to 2, Enter to 4 (dropdown), Tab to 5, Enter to 7 (MS by Research),
Tab to 8, Tab to 9, Enter to 14 (Student Details). Task 1 is done after 7 keystrokes.
Esc to 7, Esc to 1, Tab to 2, Enter to 4, Enter to 11 (Faculty), Tab to 12, Enter to 17.
That is 7 more keystrokes, 14 in total: 6 traversal and 8 context-switch.
Going from 7 to 9 can also be done by Shift+Tab twice (7 to 10 to 9), so two walks tie.
