"""End-to-end pty wrapper tests: stderr capture and exit-code forwarding."""

import subprocess
import sys

ESC = "\x1b"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "nish_tui.fmt", *args],
        capture_output=True,
        text=True,
    )


def test_wrapper_captures_stdout_and_stderr():
    # The pty merges both child streams; a plain pipe would miss stderr.
    result = run(
        "--no-separator",
        "--",
        "bash",
        "-c",
        "echo '[INFO] from stdout'; echo '[ERROR] from stderr' >&2",
    )
    assert result.returncode == 0
    assert "from stdout" in result.stdout
    assert "from stderr" in result.stdout


def test_wrapper_forwards_child_exit_code():
    result = run("--", "bash", "-c", "exit 7")
    assert result.returncode == 7


def test_wrapper_output_is_clean_when_piped():
    # Outer stdout is captured (non-TTY), so colour stays off end to end.
    result = run("--no-separator", "--", "bash", "-c", "echo '[WARN] hmm'")
    assert ESC not in result.stdout
    assert "hmm" in result.stdout
