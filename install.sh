#!/usr/bin/env bash
# nish-tui install
# Installs nish-tui as a uv tool (console script: nish-fmt).
# Implements the {install|uninstall|status} contract the parent bootstrap drives.

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOL_NAME="nish-tui"

# This project is uv-managed end to end — never bare pip/python/poetry. The whole
# contract delegates to `uv tool`, so uv on PATH is a hard requirement.
require_uv() {
  command -v uv >/dev/null || { echo "uv required (https://docs.astral.sh/uv/)" >&2; exit 1; }
}

# `uv tool list` prints one tool per line, name first. Match the name at line
# start to avoid false hits on a substring inside another tool's name.
tool_installed() {
  uv tool list 2>/dev/null | grep -q "^${TOOL_NAME} "
}

cmd_install() {
  require_uv
  # `uv tool install .` is idempotent and safe to re-run: it resolves the package
  # from REPO_DIR and is a no-op when already current. Run from REPO_DIR so the
  # "." source points at this package regardless of the caller's cwd.
  ( cd "$REPO_DIR" && uv tool install . )
  echo "  installed $TOOL_NAME (nish-fmt)"
}

cmd_uninstall() {
  require_uv
  # Guard: uv errors if the tool is absent, so only uninstall when present.
  if tool_installed; then
    uv tool uninstall "$TOOL_NAME"
    echo "  removed $TOOL_NAME"
  else
    echo "  skip    $TOOL_NAME (not installed)"
  fi
}

cmd_status() {
  require_uv
  if tool_installed; then
    printf "  %-10s %s\n" "installed" "$TOOL_NAME"
  else
    printf "  %-10s %s\n" "missing" "$TOOL_NAME"
  fi
}

case "${1:-install}" in
  install)   cmd_install ;;
  uninstall) cmd_uninstall ;;
  status)    cmd_status ;;
  -h|--help|help) echo "usage: $0 {install|uninstall|status}" ;;
  *) echo "unknown: $1" >&2; echo "usage: $0 {install|uninstall|status}" >&2; exit 1 ;;
esac
