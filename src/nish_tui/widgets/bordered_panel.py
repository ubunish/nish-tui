"""BorderedPanel: a titled, surface-coloured container.

Colours are baked from the palette so the panel looks right whether or not
``nish_tui.apply`` has run on the host app.
"""

from __future__ import annotations

from textual.containers import Container

from nish_tui.palette import PALETTE


class BorderedPanel(Container):
    """A container drawn on the surface colour with a rounded, titled border."""

    DEFAULT_CSS = f"""
    BorderedPanel {{
        background: {PALETTE['surface']};
        border: round {PALETTE['border']};
        border-title-color: {PALETTE['muted']};
        border-title-align: left;
        height: auto;
        padding: 0 1;
    }}

    /* The focused panel is the one thing on screen wearing the hot blue. */
    BorderedPanel:focus-within {{
        border: round {PALETTE['focus']};
    }}
    """

    def __init__(self, *children, title: str = "", **kwargs) -> None:
        super().__init__(*children, **kwargs)
        self.border_title = title
