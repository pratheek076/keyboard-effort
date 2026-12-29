## 1. Data files (spec: example-ui)

- [x] 1.1 Add `examples/iiitb/model.json` with the six contexts, the Enter transitions and the Esc exits
- [x] 1.2 Add the four use case files: `find_supervisor.uc`, `find_supervisor_7tasks.uc`, `direct_to_faculty.uc` and `no_esc.uc`

## 2. Tests on the example (needs the core system implemented)

- [ ] 2.1 Test the model: 18 states, 6 contexts, 57 transitions made of 36 Tab or Shift+Tab, 6 Enter and 15 Esc, with S2 nested in S1 and the other five contexts top-level
- [ ] 2.2 Test the transitions: Enter on 2 opens S2 at state 4, Enter on 5 opens S3 at state 7, and Esc on any state of S2 returns to state 2
- [ ] 2.3 Test FindSupervisorDetails: effort 14, traversal 6, context-switch 8, two tied walks, and both walks exactly as written in the spec
- [ ] 2.4 Test that of the 8 context-switch keystrokes, 6 are Enter keystrokes that enter a context and 2 are Esc keystrokes that leave one
- [ ] 2.5 Test the seven-task version: effort 14 with traversal 6 and context-switch 8
- [ ] 2.6 Test DirectToFaculty: effort 5, traversal 2, context-switch 3, one walk, and that this walk does not realize FindSupervisorDetails
- [ ] 2.7 Test that FindSupervisorDetails with `never Esc` is unrealizable

## 3. Check

- [ ] 3.1 Run all tests and `openspec validate add-iiitb-example`
