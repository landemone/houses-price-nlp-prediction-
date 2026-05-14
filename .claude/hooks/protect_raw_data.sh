#!/usr/bin/env bash
# PreToolUse hook: block any Bash command that would delete or overwrite
# files in data/raw/. Reads the proposed tool call from stdin (JSON).
#
# Exit codes:
#   0 = allow
#   2 = block (Claude sees the stderr message and adapts)
set -euo pipefail

payload="$(cat)"

# Extract command from {"tool_input": {"command": "..."}} without jq dep.
cmd="$(printf '%s' "$payload" | python3 -c '
import json, sys
try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
print((data.get("tool_input") or {}).get("command", ""))
')"

if [[ -z "$cmd" ]]; then
    exit 0
fi

# Patterns we never allow against data/raw/
patterns=(
    "rm[[:space:]].*data/raw"
    "mv[[:space:]].*data/raw"
    ">[[:space:]]*data/raw"
    "truncate[[:space:]].*data/raw"
    "shred[[:space:]].*data/raw"
)

for p in "${patterns[@]}"; do
    if printf '%s' "$cmd" | grep -Eq "$p"; then
        echo "BLOCKED: data/raw/ is read-only for agents. Command: $cmd" >&2
        exit 2
    fi
done

exit 0
