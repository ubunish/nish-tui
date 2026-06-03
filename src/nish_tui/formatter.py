"""Pure line transformer that recolours streaming terminal output.

``LineFormatter`` takes one line at a time and returns a styled copy. It never
deletes content by default: it detects a severity, colours the level token, and
tints the rest of the line in the matching palette hue. When the leading
``[tag]`` (a log source, e.g. a ROS node) changes between lines, it emits a
labelled separator so a long stream breaks into readable sections.

The transformer holds no I/O — it is driven by the pipe reader and the pty
wrapper alike, which keeps the severity grammar and colour rules in one place.

Grammar (anchored, never mid-sentence):
    [LEVEL] msg     bracketed level, anywhere in the line (ROS-style)
    LEVEL: msg      colon prefix, at line start only
    LEVEL msg       bare word, at line start only

Synonyms fold to the four palette severity tokens:
    TRACE -> debug         WARNING -> warn
    ERR / CRITICAL / FATAL -> error
"""

from __future__ import annotations

import re

from nish_tui.ansi import RESET, ansi_for

# Synonym -> palette token. Keys are upper-case; matching is case-insensitive.
_LEVELS: dict[str, str] = {
    "TRACE": "debug",
    "DEBUG": "debug",
    "INFO": "info",
    "WARN": "warn",
    "WARNING": "warn",
    "ERR": "error",
    "ERROR": "error",
    "CRITICAL": "error",
    "FATAL": "error",
}

# Longest names first so WARNING wins over WARN in the alternation.
_ALT = "|".join(sorted(_LEVELS, key=len, reverse=True))

# Bracketed level anywhere ([INFO]); brackets are structural, so safe mid-line.
_BRACKET = re.compile(rf"\[({_ALT})\]", re.IGNORECASE)
# Bare or colon-prefixed level, anchored to the start so prose "an ERROR" is ignored.
_LEADING = re.compile(rf"^\s*({_ALT})\b\s*:?", re.IGNORECASE)

# Every bracket group, used for source-tag extraction and compact stripping.
_ALL_BRACKETS = re.compile(r"\[([^\]]+)\]")
# A timestamp bracket holds only digits and dots ([1699999.123]).
_TIMESTAMP = re.compile(r"^[\d.]+$")

# SGR weight controls: bold on, then back to normal intensity (colour retained).
_BOLD = "\x1b[1m"
_NOBOLD = "\x1b[22m"


class LineFormatter:
    """Stateful per-line recolourer; state is the previous line's source tag."""

    def __init__(
        self,
        *,
        color: bool = True,
        compact: bool = False,
        separators: bool = True,
        width: int = 60,
    ) -> None:
        self._color = color
        self._compact = compact
        self._separators = separators
        self._width = width
        self._last_tag: str | None = None

    def severity(self, line: str) -> str | None:
        """Return the folded palette token for ``line``, or ``None`` if no level."""
        match = self._match(line)
        return match[0] if match else None

    def source_tag(self, line: str) -> str | None:
        """Return the leading source tag: first bracket that is not a level or timestamp."""
        for content in _ALL_BRACKETS.findall(line):
            if content.upper() in _LEVELS or _TIMESTAMP.match(content):
                continue
            return content
        return None

    def format(self, line: str) -> str:
        """Style one line, prefixing a separator when the source tag changes."""
        line = line.rstrip("\n")
        separator = self._maybe_separator(line)
        body = self._compact_line(line) if self._compact else line
        painted = self._paint(body)
        return f"{separator}\n{painted}" if separator else painted

    def _match(self, line: str) -> tuple[str, tuple[int, int]] | None:
        """Find the severity token and the span of its level word, if any."""
        leading = _LEADING.match(line)
        if leading:
            return _LEVELS[leading.group(1).upper()], leading.span(1)
        bracket = _BRACKET.search(line)
        if bracket:
            return _LEVELS[bracket.group(1).upper()], bracket.span(1)
        return None

    def _paint(self, line: str) -> str:
        """Tint the line in its severity hue with the level token in bold."""
        match = self._match(line)
        if not match or not self._color:
            return line
        _token, (start, end) = match
        color = ansi_for(_token)
        level = line[start:end]
        return f"{color}{line[:start]}{_BOLD}{level}{_NOBOLD}{line[end:]}{RESET}"

    def _maybe_separator(self, line: str) -> str | None:
        """Return a separator when ``line`` opens a new tagged section."""
        if not self._separators:
            return None
        tag = self.source_tag(line)
        if tag is None or tag == self._last_tag:
            return None
        self._last_tag = tag
        return self._separator(tag)

    def _separator(self, tag: str) -> str:
        """Build a labelled horizontal rule for a source ``tag``."""
        label = f" {tag} "
        fill = "─" * max(0, self._width - len(label) - 2)
        rule = f"──{label}{fill}"
        return f"{ansi_for('muted')}{rule}{RESET}" if self._color else rule

    def _compact_line(self, line: str) -> str:
        """Strip ROS noise — timestamp and node-tag brackets — keeping the level."""

        def keep_levels(match: re.Match[str]) -> str:
            content = match.group(1)
            return match.group(0) if content.upper() in _LEVELS else ""

        out = _ALL_BRACKETS.sub(keep_levels, line)
        out = re.sub(r"\s+:\s", " ", out)  # drop the colon orphaned by a removed tag
        return re.sub(r"\s{2,}", " ", out).strip()
