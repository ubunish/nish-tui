"""Run a child command under a pseudo-terminal and recolour its output.

``cmd | nish-fmt`` works for well-behaved programs, but ``ros2 launch`` and
``python`` detect that their stdout is a pipe and switch to block buffering —
and many log to stderr, which a plain pipe never sees. Running the child under
a pty makes it believe it owns a real terminal: it line-buffers as usual, and
its stdout and stderr are merged onto one stream the formatter can style.

The wrapper is transparent about exit status — it forwards the child's return
code so ``nish-fmt -- cmd`` can stand in for ``cmd`` in scripts.
"""

from __future__ import annotations

import os
import pty
import subprocess
import sys
from typing import IO, Sequence

from nish_tui.formatter import LineFormatter

# Read size for draining the pty master; one page is plenty for log streams.
_CHUNK = 4096


def run_pty(
    command: Sequence[str],
    formatter: LineFormatter,
    writer: IO[str] = sys.stdout,
) -> int:
    """Run ``command`` under a pty, stream styled lines, return its exit code."""
    master, slave = pty.openpty()
    proc = subprocess.Popen(
        list(command),
        stdin=slave,
        stdout=slave,
        stderr=slave,
        close_fds=True,
    )
    os.close(slave)  # only the child keeps the slave end open now

    buffer = ""
    try:
        while True:
            try:
                data = os.read(master, _CHUNK)
            except OSError:
                # Linux raises EIO on the master once the child closes the slave.
                data = b""
            if not data:
                break
            buffer += data.decode(errors="replace")
            *lines, buffer = buffer.split("\n")
            for line in lines:
                writer.write(formatter.format(line) + "\n")
            writer.flush()
    finally:
        os.close(master)

    if buffer:  # trailing text with no final newline
        writer.write(formatter.format(buffer) + "\n")
        writer.flush()

    return proc.wait()
