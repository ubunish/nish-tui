# nish-tui

A small [Textual](https://textual.textualize.io/) design system: one semantic
colour palette, a theme applier, and a few core widgets. Build clean,
colour-coded terminal UIs without re-picking colours for every app.

The palette is the contract. Widgets, the stylesheet, and downstream consumers
(a ROS2 monitor, a shell prompt) all refer to the same token names, so a single
edit re-themes everything.

## Install

```bash
pip install nish-tui
```

Requires Python 3.10+ and Textual 0.74+.

## Usage

Apply the theme to any Textual app, then compose with the widgets:

```python
from textual.app import App, ComposeResult
import nish_tui
from nish_tui import BorderedPanel, Header, LogView


@nish_tui.apply
class MyApp(App):
    def compose(self) -> ComposeResult:
        yield Header("my app")
        with BorderedPanel(title="log"):
            yield LogView(id="log")

    def on_mount(self) -> None:
        log = self.query_one("#log", LogView)
        log.log_line("info", "started")
        log.log_line("error", "something broke")
```

`nish_tui.apply` registers the palette as CSS variables and appends the bundled
stylesheet to the app's `CSS_PATH`. It works as a decorator (above) or a plain
call: `nish_tui.apply(MyApp)`.

See the design system live:

```bash
python -m nish_tui.demo
```

## Widgets

| Widget | Purpose |
| --- | --- |
| `Header` | Single-line, accent-coloured title bar. |
| `BorderedPanel` | Titled container on the surface colour with a rounded border. |
| `LogView` | Scrolling log pane; `log_line(severity, message)` colours each line. |

Widget colours are baked from the palette, so they render correctly even
without `apply` — `apply` adds the screen background and exposes the palette
variables to your own styles.

## Palette

Tokens are exposed as Textual CSS variables under an `nt-` prefix (`$nt-bg`,
`$nt-accent`), which keeps them clear of Textual's own `$surface` / `$text` /
`$accent`.

| Token | Hex | Use |
| --- | --- | --- |
| `bg` | `#0d1117` | App background. |
| `surface` | `#161b22` | Panels and cards. |
| `border` | `#30363d` | Dividers and panel edges. |
| `text` | `#e6edf3` | Primary foreground. |
| `muted` | `#8b949e` | Secondary text. |
| `accent` | `#58a6ff` | Focus, links, selection. |
| `debug` | `#8b949e` | Log: debug. |
| `info` | `#3fb950` | Log: info. |
| `warn` | `#d29922` | Log: warn. |
| `error` | `#f85149` | Log: error. |

Read tokens from Python via `nish_tui.PALETTE` (token → hex) or
`nish_tui.css_variables()` (prefixed name → hex).

## Development

```bash
pip install -e ".[test]"
pytest                      # unit + snapshot tests
pytest --snapshot-update    # refresh the widget snapshot after a visual change
```

## License

Apache-2.0
