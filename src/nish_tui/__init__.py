"""nish-tui: a small Textual design system.

Importing this package never touches a terminal, so consumers can probe for it
with a plain ``import nish_tui`` and fall back when it is absent.

Public surface:
    PALETTE        - semantic colour tokens (token name -> hex).
    css_variables  - palette as Textual CSS variables ($nt-token -> hex).
    STYLE_TCSS     - path to the bundled stylesheet.
    apply          - merge the palette + stylesheet into a Textual App subclass.

    BorderedPanel, Header, LogView - core widgets.
"""

from nish_tui.palette import PALETTE, css_variables
from nish_tui.theme import STYLE_TCSS, apply
from nish_tui.widgets import BorderedPanel, Header, LogView

__all__ = [
    "PALETTE",
    "css_variables",
    "STYLE_TCSS",
    "apply",
    "BorderedPanel",
    "Header",
    "LogView",
]

__version__ = "0.1.0"
