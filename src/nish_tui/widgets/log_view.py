"""LogView: a scrolling log pane that colours lines by severity.

Severity colours come straight from the palette, so a DEBUG line is grey, INFO
green, WARN amber, and ERROR red regardless of the host app's theme.
"""

from __future__ import annotations

from rich.text import Text
from textual.widgets import RichLog

from nish_tui.palette import PALETTE

# Severities LogView knows how to colour, low to high signal.
SEVERITIES = ("debug", "info", "warn", "error")


class LogView(RichLog):
    """A RichLog whose ``log`` method tags each line with its severity colour."""

    DEFAULT_CSS = f"""
    LogView {{
        background: {PALETTE['bg']};
        color: {PALETTE['text']};
        height: 1fr;
    }}
    """

    def __init__(self, **kwargs) -> None:
        # markup=False: severity styling is applied via Rich Text, not parsed
        # from the message, so log content is never mistaken for markup.
        kwargs.setdefault("markup", False)
        kwargs.setdefault("wrap", True)
        super().__init__(**kwargs)

    def log_line(self, severity: str, message: str) -> None:
        """Write one message, coloured by ``severity`` (defaults to text colour)."""
        colour = PALETTE.get(severity.lower(), PALETTE["text"])
        line = Text()
        line.append(f"{severity.upper():<5} ", style=f"bold {colour}")
        line.append(message, style=colour)
        self.write(line)
