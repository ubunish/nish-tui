"""End-to-end pipe tests: run nish-fmt as a subprocess and inspect its output.

stdout is captured (not a TTY), so colour auto-disables; these tests pin the
structural behaviour — separators, compact stripping, clean piping — while the
colour rules are covered by the ansi and formatter unit tests.
"""

import subprocess
import sys

ESC = "\x1b"


def run(text: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "nish_tui.fmt", *args],
        input=text,
        capture_output=True,
        text=True,
    )


def test_pipe_exits_zero_and_passes_content_through():
    result = run("[INFO] hello\n")
    assert result.returncode == 0
    assert "hello" in result.stdout


def test_piped_output_has_no_escape_codes():
    # Non-TTY stdout must auto-disable colour: `nish-fmt | cat` stays clean.
    result = run("[ERROR] boom\n[INFO] ok\n")
    assert ESC not in result.stdout


def test_separator_appears_on_tag_change():
    result = run("[node-a] [INFO] one\n[node-b] [INFO] two\n")
    assert "── node-a" in result.stdout
    assert "── node-b" in result.stdout


def test_no_separator_flag_suppresses_rules():
    result = run("[node-a] [INFO] one\n", "--no-separator")
    assert "──" not in result.stdout


def test_compact_flag_strips_ros_noise():
    line = "[talker-1] [INFO] [1699999.123] [talker]: Publishing\n"
    result = run(line, "--compact", "--no-separator")
    assert result.stdout.strip() == "[INFO] Publishing"
