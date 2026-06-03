"""Semantic colour palette for nish-tui.

The palette is the design-system contract: every widget, stylesheet, and
downstream consumer (fm-tui, the shell prompt) refers to these token names
rather than raw hex, so a single edit here re-themes everything.

Tokens are exposed as Textual CSS variables under an ``nt-`` prefix
(``$nt-bg``, ``$nt-accent``, ...). The prefix keeps them clear of Textual's
own design tokens (``$surface``, ``$text``, ``$accent``), which share names
but carry different values.
"""

from __future__ import annotations

# Token -> hex. Grouped: structural, text, accent, then log severities.
PALETTE: dict[str, str] = {
    # Structural
    "bg": "#0d1117",       # app background — deepest layer
    "surface": "#161b22",  # panels and cards sitting above the background
    "border": "#30363d",   # hairline dividers and panel edges
    # Text
    "text": "#e6edf3",     # primary foreground
    "muted": "#8b949e",    # secondary / de-emphasised text
    # Accent
    "accent": "#58a6ff",   # focus, links, selected state
    # Log severities — ordered low to high signal
    "debug": "#8b949e",    # grey, blends with muted
    "info": "#3fb950",     # green
    "warn": "#d29922",     # amber
    "error": "#f85149",    # red
}

# CSS variable namespace prefix.
_PREFIX = "nt-"


def css_variables() -> dict[str, str]:
    """Return the palette as Textual CSS variables.

    Keys are prefixed (``nt-bg``) so they reference as ``$nt-bg`` in TCSS and
    never collide with Textual's built-in design tokens. Feed the result into
    ``App.get_css_variables`` to make the whole palette available in styles.
    """
    return {f"{_PREFIX}{token}": value for token, value in PALETTE.items()}
