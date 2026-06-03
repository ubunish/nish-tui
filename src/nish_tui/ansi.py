"""24-bit ANSI colour codes derived from the nish-tui palette.

Turns palette hex tokens into truecolor ANSI escape sequences, so the same
design tokens that style Textual widgets can colour plain terminal streams.

Colour is suppressed when the ``NO_COLOR`` environment variable is set or when
the target stream is not a TTY, keeping piped output (``nish-fmt | grep``) free
of escape codes.
"""

from __future__ import annotations

import os
from typing import IO

from nish_tui.palette import PALETTE

# Resets all attributes back to the terminal default.
RESET = "\x1b[0m"


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    """Split a ``#RRGGBB`` string into an ``(r, g, b)`` triple of 0-255 ints."""
    value = value.lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def fg(value: str) -> str:
    """Return the 24-bit ANSI foreground escape for a ``#RRGGBB`` colour."""
    r, g, b = hex_to_rgb(value)
    return f"\x1b[38;2;{r};{g};{b}m"


def ansi_for(token: str) -> str:
    """Return the ANSI foreground escape for a palette ``token``.

    Unknown tokens fall back to the primary text colour, mirroring how the
    Textual widgets degrade gracefully rather than raise.
    """
    return fg(PALETTE.get(token, PALETTE["text"]))


def color_enabled(stream: IO[str] | None = None) -> bool:
    """Decide whether colour should be emitted for ``stream``.

    Colour is off when ``NO_COLOR`` is set (any value, per the no-color.org
    convention) or when ``stream`` is not a TTY. A ``None`` stream is treated
    as colour-capable, leaving the choice to the caller.
    """
    if os.environ.get("NO_COLOR") is not None:
        return False
    if stream is None:
        return True
    isatty = getattr(stream, "isatty", None)
    return bool(isatty()) if callable(isatty) else False
