"""A small showcase app for the nish-tui widgets and palette.

Run it directly to eyeball the design system::

    python -m nish_tui.demo

The same app backs the snapshot test, so one definition covers both the manual
smoke check and the regression baseline.
"""

from __future__ import annotations

from textual.app import App, ComposeResult

import nish_tui
from nish_tui.widgets import BorderedPanel, Header, LogView
from nish_tui.widgets.log_view import SEVERITIES


@nish_tui.apply
class DemoApp(App):
    """Header over a bordered panel wrapping a severity-coloured log."""

    TITLE = "nish-tui demo"

    def compose(self) -> ComposeResult:
        yield Header("nish-tui demo")
        with BorderedPanel(title="log"):
            yield LogView(id="log")

    def on_mount(self) -> None:
        log = self.query_one("#log", LogView)
        for severity in SEVERITIES:
            log.log_line(severity, f"this is a {severity} message")


def main() -> None:
    DemoApp().run()


if __name__ == "__main__":
    main()
