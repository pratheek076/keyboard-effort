## Why

The IIIT-B example has one meaningful use case. To evaluate usability over a set
of use cases, and to compare two designs of the same interface, we need a richer
generic interface. A small e-commerce shop is familiar to any reviewer, has
several pages, a nested dialog and header navigation, and supports use cases that
need more steps than a direct route would suggest.

## What Changes

- Specify a generic e-commerce interface as a hierarchical statechart: nine pages with Header, Main and Footer regions, and a MiniCart dialog nested in the Product page.
- Specify two design variants of it: a baseline, and one with a skip link on every page.
- Specify six reference use cases for the shop as ordered tasks.
- Specify a use-case suite: run a set of use cases on one model, and compare the effort of the same set across two models.

No keystroke counts are fixed in these specs. Expected counts are derived and
checked by hand when the example is implemented.

## Capabilities

### New Capabilities

- `example-shop`: the shop statechart, its two design variants and its reference use cases
- `usecase-suite`: running a set of use cases on a model and comparing two models

### Modified Capabilities

None.

## Impact

Adds specs only. The implementation change that follows adds the model files, the
use case files and the suite reporting.
