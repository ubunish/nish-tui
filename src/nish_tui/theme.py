"""Theme application: wire the palette into a Textual App.

``apply`` is the single integration point. It registers the palette as CSS
variables and appends the bundled stylesheet to the app's ``CSS_PATH``, so a
consumer only has to call it once::

    from textual.app import App
    import nish_tui

    @nish_tui.apply
    class MyApp(App):
        ...

It mutates the class in place and returns it, so it works as a decorator or a
plain call.
"""

from __future__ import annotations

from pathlib import Path
from typing import TypeVar

from textual.app import App

from nish_tui.palette import css_variables

# Path to the bundled stylesheet — also useful directly as a CSS_PATH entry.
STYLE_TCSS = Path(__file__).parent / "style.tcss"

AppT = TypeVar("AppT", bound=type[App])


def apply(app_cls: AppT) -> AppT:
    """Merge the nish-tui palette and stylesheet into ``app_cls``.

    Registers the palette CSS variables (via ``get_css_variables``) and appends
    the stylesheet to ``CSS_PATH``. Existing variables and styles are kept; the
    palette is layered on top.
    """
    # Layer the stylesheet onto whatever CSS_PATH the app already declares.
    existing = app_cls.CSS_PATH
    if existing is None:
        paths: list = []
    elif isinstance(existing, list):
        paths = list(existing)
    else:
        paths = [existing]
    app_cls.CSS_PATH = [*paths, STYLE_TCSS]

    # Merge palette variables on top of the app's own (and Textual's defaults).
    original_get_css_variables = app_cls.get_css_variables

    def get_css_variables(self) -> dict[str, str]:
        variables = dict(original_get_css_variables(self))
        variables.update(css_variables())
        return variables

    app_cls.get_css_variables = get_css_variables  # type: ignore[method-assign]
    return app_cls
