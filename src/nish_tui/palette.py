"""Semantic colour palette for nish-tui.

The palette is the design-system contract: every widget, stylesheet, and
downstream consumer (fm-tui, the shell prompt, the Ghostty theme) refers to
these token names rather than raw hex, so a single edit here re-themes
everything.

Tokens are exposed as Textual CSS variables under an ``nt-`` prefix
(``$nt-bg``, ``$nt-accent``, ...). The prefix keeps them clear of Textual's
own design tokens (``$surface``, ``$text``, ``$accent``), which share names
but carry different values.

The values below are the "arc reactor" ramp: a near-black base, cool steel
surfaces, and a single electric cyan carrying every accent. Pop comes from
using one saturated colour sparingly, not from many.
"""

from __future__ import annotations

# Token -> hex. Grouped: structural, text, accent, then log severities.
PALETTE: dict[str, str] = {
    # Structural
    "bg": "#05070d",       # app background — deepest layer
    "surface": "#0b1017",  # panels and cards sitting above the background
    "border": "#16202b",   # hairline dividers and panel edges
    # Text
    "text": "#dde7f0",     # primary foreground
    "muted": "#5c6b7d",    # secondary / de-emphasised text
    # Accent
    "accent": "#33e1ff",   # links, titles, selected state
    "focus": "#2f81ff",    # the focused element — hotter than accent
    # Log severities — ordered low to high signal
    "debug": "#5c6b7d",    # grey, blends with muted
    "info": "#2ee6a8",     # mint
    "warn": "#ffb339",     # amber
    "error": "#ff4d6d",    # red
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
