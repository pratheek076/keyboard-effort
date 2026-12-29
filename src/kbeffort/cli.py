"""The `kbeffort` command: effort of a use case on a statechart model.

    kbeffort MODEL.json USECASE.uc [--walks N]

Exit status: 0 realizable, 1 unrealizable, 2 the files could not be read.
"""

from __future__ import annotations

import argparse
import sys

from .model import Edge, Statechart
from .search import Result, shortest
from .usecase import load, validate


def _step(chart: Statechart, i: int, e: Edge) -> str:
    return f"  {i:>2}. {e.src} --{e.key}--> {e.dst}   ({chart.classify(e)})"


def format_result(chart: Statechart, r: Result, walks: int = 1) -> str:
    if not r.realizable:
        return f"Use case {r.usecase}: UNREALIZABLE. No walk completes all the tasks."
    lines = [
        f"Use case {r.usecase}",
        f"Effort: {r.effort} keystrokes = traversal {r.traversal} + context-switch {r.context_switch}",
        f"Tied shortest walks: {r.tied}",
    ]
    for k, walk in enumerate(r.walks[: max(walks, 1)], start=1):
        lines.append(f"Walk {k}:" if walks > 1 else "Walk:")
        lines.extend(_step(chart, i, e) for i, e in enumerate(walk, start=1))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="kbeffort", description=__doc__.split("\n")[0])
    parser.add_argument("model", help="statechart model file (JSON)")
    parser.add_argument("usecase", help="use case file (.uc)")
    parser.add_argument("--walks", type=int, default=1, metavar="N", help="print up to N tied shortest walks (default 1)")
    args = parser.parse_args(argv)
    try:
        chart = Statechart.load(args.model)
        uc = load(args.usecase)
        validate(uc, chart)
        result = shortest(chart, uc, limit=max(args.walks, 1))
    except (OSError, ValueError) as err:  # ModelError and UseCaseError are ValueErrors
        print(f"kbeffort: {err}", file=sys.stderr)
        return 2
    print(format_result(chart, result, args.walks))
    return 0 if result.realizable else 1


if __name__ == "__main__":
    raise SystemExit(main())
