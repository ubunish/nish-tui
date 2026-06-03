"""ANSI contract tests: hex conversion, escape format, and the colour guard."""

import io

from nish_tui.ansi import RESET, ansi_for, color_enabled, fg, hex_to_rgb
from nish_tui.palette import PALETTE


def test_hex_to_rgb_splits_channels():
    assert hex_to_rgb("#0d1117") == (13, 17, 23)
    # Leading hash is optional.
    assert hex_to_rgb("ffffff") == (255, 255, 255)


def test_fg_emits_24bit_escape():
    assert fg("#f85149") == "\x1b[38;2;248;81;73m"


def test_ansi_for_known_token_matches_palette():
    assert ansi_for("error") == fg(PALETTE["error"])


def test_ansi_for_unknown_token_falls_back_to_text():
    assert ansi_for("does-not-exist") == fg(PALETTE["text"])


def test_reset_is_the_standard_sgr_reset():
    assert RESET == "\x1b[0m"


def test_color_disabled_when_no_color_set(monkeypatch):
    monkeypatch.setenv("NO_COLOR", "1")
    assert color_enabled(None) is False


def test_color_disabled_when_no_color_empty(monkeypatch):
    # The convention disables on presence, regardless of value.
    monkeypatch.setenv("NO_COLOR", "")
    assert color_enabled(None) is False


def test_color_enabled_for_none_stream_without_no_color(monkeypatch):
    monkeypatch.delenv("NO_COLOR", raising=False)
    assert color_enabled(None) is True


def test_color_disabled_for_non_tty_stream(monkeypatch):
    monkeypatch.delenv("NO_COLOR", raising=False)
    # A StringIO reports isatty() == False, standing in for a pipe.
    assert color_enabled(io.StringIO()) is False


def test_color_enabled_for_tty_stream(monkeypatch):
    monkeypatch.delenv("NO_COLOR", raising=False)

    class FakeTTY(io.StringIO):
        def isatty(self) -> bool:
            return True

    assert color_enabled(FakeTTY()) is True
