"""LineFormatter tests: grammar detection, synonym folding, separators, compact."""

from nish_tui.ansi import RESET, ansi_for
from nish_tui.formatter import LineFormatter


def plain() -> LineFormatter:
    # Colour off keeps assertions about structure free of escape codes.
    return LineFormatter(color=False)


# -- Detection: each anchored form --------------------------------------------


def test_detects_bracket_form():
    assert plain().severity("[ERROR] disk full") == "error"


def test_detects_colon_prefix_form():
    assert plain().severity("ERROR: disk full") == "error"


def test_detects_bare_leading_form():
    assert plain().severity("ERROR disk full") == "error"


def test_detects_level_in_ros_line():
    line = "[talker-1] [INFO] [1699999.123] [talker]: Publishing"
    assert plain().severity(line) == "info"


def test_ignores_mid_sentence_level():
    assert plain().severity("an ERROR occurred while reading") is None


def test_untagged_plain_line_has_no_severity():
    assert plain().severity("just some output") is None


# -- Synonym folding ----------------------------------------------------------


def test_synonyms_fold_to_palette_tokens():
    fmt = plain()
    assert fmt.severity("WARNING: low memory") == "warn"
    assert fmt.severity("ERR: bad") == "error"
    assert fmt.severity("[CRITICAL] meltdown") == "error"
    assert fmt.severity("FATAL boom") == "error"
    assert fmt.severity("TRACE stepping") == "debug"


def test_warning_wins_over_warn_prefix():
    # The alternation must not clip WARNING down to WARN.
    assert plain().severity("WARNING: x") == "warn"


# -- Source tag + separators --------------------------------------------------


def test_source_tag_skips_level_and_timestamp_brackets():
    line = "[talker-1] [INFO] [1699999.123] [talker]: hi"
    assert plain().source_tag(line) == "talker-1"


def test_separator_emitted_on_first_and_changed_tag():
    fmt = LineFormatter(color=False)
    first = fmt.format("[node-a] [INFO] start")
    assert first.splitlines()[0].startswith("──")
    assert "node-a" in first.splitlines()[0]


def test_no_separator_when_tag_unchanged():
    fmt = LineFormatter(color=False)
    fmt.format("[node-a] [INFO] one")
    second = fmt.format("[node-a] [INFO] two")
    assert "──" not in second


def test_separator_on_tag_change():
    fmt = LineFormatter(color=False)
    fmt.format("[node-a] [INFO] one")
    changed = fmt.format("[node-b] [INFO] two")
    assert changed.splitlines()[0].startswith("──")
    assert "node-b" in changed.splitlines()[0]


def test_separators_disabled():
    fmt = LineFormatter(color=False, separators=False)
    assert "──" not in fmt.format("[node-a] [INFO] one")


def test_tagless_output_gets_no_separator():
    fmt = LineFormatter(color=False)
    assert "──" not in fmt.format("INFO: no source tag here")


# -- Compact stripping --------------------------------------------------------


def test_compact_strips_tags_and_timestamps_keeps_level():
    fmt = LineFormatter(color=False, compact=True, separators=False)
    line = "[talker-1] [INFO] [1699999.123] [talker]: Publishing"
    assert fmt.format(line) == "[INFO] Publishing"


def test_compact_leaves_plain_line_untouched():
    fmt = LineFormatter(color=False, compact=True, separators=False)
    assert fmt.format("hello world") == "hello world"


# -- Colour application -------------------------------------------------------


def test_paint_wraps_line_in_severity_colour():
    fmt = LineFormatter(color=True, separators=False)
    out = fmt.format("[ERROR] boom")
    assert out.startswith(ansi_for("error"))
    assert out.endswith(RESET)


def test_no_color_emits_no_escape_codes():
    fmt = LineFormatter(color=False, separators=False)
    assert fmt.format("[ERROR] boom") == "[ERROR] boom"
