"""nish-fmt: recolour a command's terminal output with the nish-tui palette.

Reads lines from stdin, runs each through :class:`LineFormatter`, and writes the
styled result to stdout. There are two front-ends. The canonical one is a pipe::

    ros2 launch fm_bringup demo.launch.py 2>&1 | nish-fmt

The other runs a command under a pty, which captures stderr and stops the child
from block-buffering when it sees a pipe::

    nish-fmt -- ros2 launch fm_bringup demo.launch.py

Colour follows the palette's safety rules: ``--no-color`` forces it off, and it
auto-disables when stdout is not a TTY, so ``nish-fmt | grep`` stays clean.
"""

from __future__ import annotations

import argparse
import sys
from typing import IO, Sequence

from nish_tui.ansi import color_enabled
from nish_tui.formatter import LineFormatter
from nish_tui.pty_runner import run_pty


def build_parser() -> argparse.ArgumentParser:
    """Construct the argument parser for the nish-fmt CLI."""
    parser = argparse.ArgumentParser(
        prog="nish-fmt",
        description="Recolour terminal output with the nish-tui palette.",
        epilog="Pipe form: cmd | nish-fmt    Wrapper form: nish-fmt -- cmd",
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
    parser.add_argument(
        "command",
        nargs=argparse.REMAINDER,
        help="-- followed by a command to run under a pty instead of reading stdin",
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

    # argparse.REMAINDER keeps the literal "--", strip it to get the command.
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if command:
        return run_pty(command, formatter)

    run_pipe(formatter, sys.stdin, sys.stdout)
    return 0


if __name__ == "__main__":  # pragma: no cover - exercised via `python -m nish_tui.fmt`
    sys.exit(main())
