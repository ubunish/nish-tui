"""Header: a single-line title bar in the accent colour."""

from __future__ import annotations

from textual.widgets import Static

from nish_tui.palette import PALETTE


class Header(Static):
    """A bold, accent-coloured title bar sitting on the surface colour."""

    DEFAULT_CSS = f"""
    Header {{
        background: {PALETTE['surface']};
        color: {PALETTE['accent']};
        text-style: bold;
        height: 1;
        padding: 0 1;
    }}
    """

    def __init__(self, title: str = "", **kwargs) -> None:
        super().__init__(title, **kwargs)
