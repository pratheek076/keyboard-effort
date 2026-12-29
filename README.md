# keyboard-effort

Minimum keystroke effort of navigational use cases on a hierarchical keyboard-focus statechart.

## Scope

- **In scope:** navigational use cases. A use case is an ordered list of milestone tasks. Its effort is the length of the shortest walk through the keyboard-focus statechart that completes the tasks in order, split into traversal effort and context-switch effort.
- **Out of scope for now:** actuational use cases (guards, state variables, application data), model checking, and extracting a statechart from a real website.

The requirements live in `openspec/`. Read `openspec/changes/define-core-system/` first.

## Usage

```bash
kbeffort examples/iiitb/model.json examples/iiitb/find_supervisor.uc
```

```
Use case FindSupervisorDetails
Effort: 14 keystrokes = traversal 6 + context-switch 8
Tied shortest walks: 2
Walk:
   1. 1 --Tab--> 2   (traversal)
   ...
```

`--walks N` lists up to N tied shortest walks. Exit status is 0 for a realizable use case, 1 for an unrealizable one and 2 if a file cannot be read.

## Development

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e . pytest
pytest
```

Python 3.10 or newer, standard library only.
