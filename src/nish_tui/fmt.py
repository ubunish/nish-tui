"""nish-fmt: recolour a command's terminal output with the nish-tui palette.

Reads lines from stdin, runs each through :class:`LineFormatter`, and writes the
styled result to stdout. The canonical use is a pipe::

    ros2 launch fm_bringup demo.launch.py 2>&1 | nish-fmt

Colour follows the palette's safety rules: ``--no-color`` forces it off, and it
auto-disables when stdout is not a TTY, so ``nish-fmt | grep`` stays clean.
"""

from __future__ import annotations

import argparse
import sys
from typing import IO, Sequence

from nish_tui.ansi import color_enabled
from nish_tui.formatter import LineFormatter


def build_parser() -> argparse.ArgumentParser:
    """Construct the argument parser for the nish-fmt CLI."""
    parser = argparse.ArgumentParser(
        prog="nish-fmt",
        description="Recolour terminal output with the nish-tui palette.",
    )
    parser.add_argument(
        "--compact",
        action="store_true",
        help="strip redundant ROS node tags and timestamps, keeping the level",
    )
    parser.add_argument(
        "--no-separator",
        dest="separators",
        action="store_false",
        help="do not emit labelled rules when the source tag changes",
    )
    parser.add_argument(
        "--no-color",
        dest="color",
        action="store_false",
        help="never emit colour, even on a TTY",
    )
    return parser


def run_pipe(formatter: LineFormatter, reader: IO[str], writer: IO[str]) -> None:
    """Stream every line from ``reader`` through ``formatter`` into ``writer``."""
    for line in reader:
        writer.write(formatter.format(line) + "\n")
        writer.flush()


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the ``nish-fmt`` console script."""
    args = build_parser().parse_args(argv)
    color = args.color and color_enabled(sys.stdout)
    formatter = LineFormatter(
        color=color,
        compact=args.compact,
        separators=args.separators,
    )
    run_pipe(formatter, sys.stdin, sys.stdout)
    return 0


if __name__ == "__main__":  # pragma: no cover - exercised via `python -m nish_tui.fmt`
    sys.exit(main())
