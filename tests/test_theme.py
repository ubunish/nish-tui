"""Theme application tests: apply() wires palette variables and the stylesheet."""

from textual.app import App

import nish_tui
from nish_tui.theme import STYLE_TCSS, apply


def test_apply_appends_stylesheet_to_css_path():
    class Bare(App):
        pass

    apply(Bare)
    assert STYLE_TCSS in Bare.CSS_PATH


def test_apply_preserves_existing_css_path():
    class WithCss(App):
        CSS_PATH = "own.tcss"

    apply(WithCss)
    assert "own.tcss" in WithCss.CSS_PATH
    assert STYLE_TCSS in WithCss.CSS_PATH


def test_apply_merges_palette_variables():
    class Themed(App):
        pass

    apply(Themed)
    app = Themed()
    variables = app.get_css_variables()
    assert variables["nt-bg"] == nish_tui.PALETTE["bg"]
    assert variables["nt-error"] == nish_tui.PALETTE["error"]


def test_apply_keeps_textual_builtin_variables():
    class Themed(App):
        pass

    apply(Themed)
    app = Themed()
    variables = app.get_css_variables()
    # Textual's own variables survive the merge.
    assert "primary" in variables


def test_apply_returns_class_for_decorator_use():
    class Decorated(App):
        pass

    assert apply(Decorated) is Decorated
