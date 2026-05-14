#!/usr/bin/env bash
# PostToolUse hook: auto-format Python files just edited by Claude.
# Runs `ruff format` if available, falls back to `black`, otherwise no-op.
set -euo pipefail

payload="$(cat)"

file_path="$(printf '%s' "$payload" | python3 -c '
import json, sys
try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
print((data.get("tool_input") or {}).get("file_path", ""))
')"

if [[ -z "$file_path" || "$file_path" != *.py ]]; then
    exit 0
fi

if command -v ruff >/dev/null 2>&1; then
    ruff format --silent "$file_path" || true
elif command -v black >/dev/null 2>&1; then
    black --quiet "$file_path" || true
fi

exit 0
