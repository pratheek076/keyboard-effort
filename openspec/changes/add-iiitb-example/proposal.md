## Why

The core specs are abstract. A small, concrete interface with hand-checked
answers gives every requirement a test case and shows a reviewer what the
system computes. The interface is the hand-drawn IIIT-B faculty and student
pages: a home page with a nested People dropdown, and four further pages.

## What Changes

- Specify one example interface as a hierarchical statechart (six contexts, 18 states).
- Specify four reference use cases with their expected effort, worked out by hand.
- Provide the model and use cases as data files under `examples/iiitb/`.

## Capabilities

### New Capabilities

- `example-ui`: the IIIT-B example statechart and its reference use cases with expected results

### Modified Capabilities

None.

## Impact

Adds data files only. The expected results become the first acceptance tests
for the implementation.
