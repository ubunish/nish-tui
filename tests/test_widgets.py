"""Widget tests: a snapshot of the demo app plus LogView severity behaviour."""

from rich.text import Text

from nish_tui.demo import DemoApp
from nish_tui.palette import PALETTE
from nish_tui.widgets import LogView


def test_demo_app_snapshot(snap_compare):
    """The composed design system renders to its recorded baseline."""
    assert snap_compare(DemoApp())


def test_log_line_colours_by_severity():
    log = LogView()
    captured: list[Text] = []
    log.write = captured.append  # type: ignore[method-assign]

    log.log_line("error", "boom")

    (line,) = captured
    assert "boom" in line.plain
    # The message span carries the error colour.
    assert any(PALETTE["error"] in str(span.style) for span in line.spans)


def test_log_line_unknown_severity_falls_back_to_text():
    log = LogView()
    captured: list[Text] = []
    log.write = captured.append  # type: ignore[method-assign]

    log.log_line("trace", "hmm")

    (line,) = captured
    assert any(PALETTE["text"] in str(span.style) for span in line.spans)
