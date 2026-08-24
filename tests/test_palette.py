"""Palette contract tests: token coverage, valid hex, CSS-variable namespacing."""

import re

from nish_tui.palette import PALETTE, css_variables

EXPECTED_TOKENS = {
    "bg",
    "surface",
    "border",
    "text",
    "muted",
    "accent",
    "focus",
    "debug",
    "info",
    "warn",
    "error",
}

HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def test_palette_covers_expected_tokens():
    assert set(PALETTE) == EXPECTED_TOKENS


def test_palette_values_are_six_digit_hex():
    for token, value in PALETTE.items():
        assert HEX.match(value), f"{token} = {value!r} is not #RRGGBB"


def test_css_variables_are_prefixed_and_complete():
    variables = css_variables()
    assert set(variables) == {f"nt-{token}" for token in EXPECTED_TOKENS}
    # Values pass through unchanged.
    assert variables["nt-accent"] == PALETTE["accent"]


def test_css_variables_avoid_textual_builtin_names():
    # Textual ships $surface, $text, $accent — the prefix must keep us clear.
    for name in css_variables():
        assert name not in {"surface", "text", "accent", "background", "panel"}
