#!/usr/bin/env bash
# Stop / SubagentStop hook: emit a desktop / terminal bell notification
# when a long-running run finishes, so the user can step away during
# `run_pipeline.py` and come back when it's done.
set -euo pipefail

# Read payload (currently unused, but consume stdin so the harness doesn't
# block on a non-reading hook).
cat >/dev/null || true

msg="Claude finished — review the pipeline output."

if command -v notify-send >/dev/null 2>&1; then
    notify-send "Claude Code" "$msg" || true
elif command -v osascript >/dev/null 2>&1; then
    osascript -e "display notification \"$msg\" with title \"Claude Code\"" || true
else
    # ANSI bell as fallback.
    printf '\a'
fi

exit 0
