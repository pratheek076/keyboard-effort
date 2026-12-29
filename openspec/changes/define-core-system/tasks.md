## 1. Project setup

- [x] 1.1 Create the Python package `kbeffort` under `src/` with a `pyproject.toml` (Python 3.10 or newer, standard library only, pytest for tests, a `kbeffort` command)
- [x] 1.2 Create the `tests/` folder and a README section that states the scope: navigational use cases only

## 2. Statechart model (spec: statechart-model)

- [x] 2.1 Define the data structures: contexts (states, parent, initial, region flag, focus order, wrap flag), transitions (source, key, destination) and context exits
- [x] 2.2 Check that state and context identifiers are unique
- [x] 2.3 Load a model from JSON, failing with an error that names any unknown identifier
- [x] 2.4 Reject nondeterministic models (same source and key, different destination)
- [x] 2.5 Resolve the hierarchy: innermost context of a state, ancestors, membership, and the interaction context of a state
- [x] 2.6 Resolve initial states, including an initial state given as a nested context
- [x] 2.7 Build the Tab and Shift+Tab transitions from each focus order, splicing in nested contexts that the order lists, with wrapping by default and no wrapping when declared
- [x] 2.8 Apply context exits to every state of the context and its nested contexts, the innermost exit winning
- [x] 2.9 Classify every transition as traversal or context-switch by its effect on the interaction context
- [x] 2.10 Write a test for every scenario of the statechart-model spec

## 3. Use-case language (spec: usecase-language)

- [x] 3.1 Parse the text notation: `usecase`, `start`, task lines `Tn: in C at S`, `never`, `avoid`, and `#` comments
- [x] 3.2 Resolve the start (a state, or a context meaning its initial state)
- [x] 3.3 Evaluate a task postcondition against a state, with membership following the hierarchy
- [x] 3.4 Validate against a model, rejecting unknown identifiers with an error that names them, and rejecting a use case with no tasks
- [x] 3.5 Write a test for every scenario of the usecase-language spec

## 4. Effort search (spec: effort-search)

- [ ] 4.1 Compile the tasks to the progress automaton, advancing at most one stage per keystroke and only on arrival by a keystroke
- [ ] 4.2 Search the product of statechart and automaton for the shortest walk, honouring `never` and `avoid`, allowing revisits, and ending at the keystroke that completes the last task
- [ ] 4.3 Report unrealizable use cases and return no walk for them
- [ ] 4.4 Count the tied shortest walks and list them up to a limit
- [ ] 4.5 Report the effort split into traversal and context-switch
- [ ] 4.6 Add the `kbeffort` command that takes a model file and a use case file and prints the result
- [ ] 4.7 Write a test for every scenario of the effort-search spec

## 5. Check

- [ ] 5.1 Run all tests and `openspec validate define-core-system`
- [ ] 5.2 Walk through each spec requirement once and confirm that a test covers it
