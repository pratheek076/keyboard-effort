"""Command line entry point. Implemented in task 4.6 of the define-core-system change."""

from __future__ import annotations

import sys


def main(argv: list[str] | None = None) -> int:
    print("kbeffort: the command is not implemented yet (task 4.6 of define-core-system).", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
