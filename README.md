# nish-tui

A small [Textual](https://textual.textualize.io/) design system: one semantic
colour palette, a theme applier, and a few core widgets. Build clean,
colour-coded terminal UIs without re-picking colours for every app.

The palette is the contract. Widgets, the stylesheet, and downstream consumers
(a ROS2 monitor, a shell prompt) all refer to the same token names, so a single
edit re-themes everything.

## Install

```bash
uv pip install nish-tui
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
uv run -m nish_tui.demo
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
| `bg` | `#05070d` | App background. |
| `surface` | `#0b1017` | Panels and cards. |
| `border` | `#16202b` | Dividers and panel edges. |
| `text` | `#dde7f0` | Primary foreground. |
| `muted` | `#5c6b7d` | Secondary text. |
| `accent` | `#33e1ff` | Links, titles, selection. |
| `focus` | `#2f81ff` | The focused element. |
| `debug` | `#5c6b7d` | Log: debug. |
| `info` | `#2ee6a8` | Log: info. |
| `warn` | `#ffb339` | Log: warn. |
| `error` | `#ff4d6d` | Log: error. |

Read tokens from Python via `nish_tui.PALETTE` (token → hex) or
`nish_tui.css_variables()` (prefixed name → hex).

## nish-fmt

`nish-fmt` extends the palette from interactive Textual apps to plain streaming
output. Pipe any command through it and the same severity tokens colour-code the
lines, with labelled separators when the log source changes. It recolours only —
it never deletes text — so it is safe on arbitrary output.

Two front-ends. The pipe is the simple case:

```bash
ros2 launch fm_bringup demo.launch.py 2>&1 | nish-fmt
```

The wrapper runs a command under a pseudo-terminal. Use it when the child
buffers because it sees a pipe, or logs to stderr — `ros2 launch` and `python`
do both. The pty makes the child believe it owns a terminal, so it line-buffers
as usual and both streams are captured. The child's exit code is forwarded:

```bash
nish-fmt -- ros2 launch fm_bringup demo.launch.py
```

Before and after:

```
[talker-1] [INFO] [1699999.123] [talker]: Publishing: 'Hello 4'
```

```
── talker-1 ───────────────────────────────────────────────
[INFO] Publishing: 'Hello 4'          # --compact, INFO in green
```

### Flags

| Flag | Effect |
| --- | --- |
| `--compact` | Strip redundant ROS node tags and timestamps, keeping the level. |
| `--no-separator` | Suppress the labelled rules emitted on a source-tag change. |
| `--no-color` | Never emit colour, even on a TTY. |

Colour is also suppressed automatically when `NO_COLOR` is set or when stdout is
not a TTY, so `nish-fmt | grep` stays free of escape codes.

### Severity grammar

The level is matched only where it is structural — a bracketed `[LEVEL]`
anywhere in the line, or a `LEVEL:` / bare `LEVEL` at the line start. Prose like
"an ERROR occurred" mid-sentence is left untouched. Synonyms fold to the four
palette severity tokens:

| Input | Token | Colour |
| --- | --- | --- |
| `TRACE`, `DEBUG` | `debug` | grey |
| `INFO` | `info` | green |
| `WARN`, `WARNING` | `warn` | amber |
| `ERR`, `ERROR`, `CRITICAL`, `FATAL` | `error` | red |

## Development

```bash
uv pip install -e ".[test]"
uv run pytest                   # unit + snapshot tests
uv run pytest --snapshot-update # refresh the widget snapshot after a visual change
```

## License

Apache-2.0
