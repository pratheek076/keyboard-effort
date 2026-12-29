# keyboard-effort

Minimum keystroke effort of navigational use cases on a hierarchical keyboard-focus statechart.

## Scope

- **In scope:** navigational use cases. A use case is an ordered list of milestone tasks. Its effort is the length of the shortest walk through the keyboard-focus statechart that completes the tasks in order, split into traversal effort and context-switch effort.
- **Out of scope for now:** actuational use cases (guards, state variables, application data), model checking, and extracting a statechart from a real website.

The requirements live in `openspec/`. Read `openspec/changes/define-core-system/` first.

## Development

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e . pytest
pytest
```

Python 3.10 or newer, standard library only.
