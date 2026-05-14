#!/usr/bin/env bash
# SessionStart hook: surface project status so the session begins with
# accurate situational awareness (env, datasets, cache freshness).
set -euo pipefail

echo "=== houses-price-nlp-prediction — session start ==="

if [[ -f .env ]]; then
    echo "[ok] .env present"
else
    echo "[warn] .env missing — copy .env.example and set OPENAI_API_KEY"
fi

for f in data/raw/houses_dataset.csv data/raw/job_descriptions.csv; do
    if [[ -f "$f" ]]; then
        size=$(stat -c%s "$f" 2>/dev/null || stat -f%z "$f")
        echo "[ok] $f ($size bytes)"
    else
        echo "[warn] $f missing"
    fi
done

if [[ -d outputs/cache ]]; then
    n=$(find outputs/cache -type f 2>/dev/null | wc -l | tr -d ' ')
    echo "[info] outputs/cache contains $n entries"
else
    echo "[info] outputs/cache not yet populated"
fi

branch="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo unknown)"
echo "[info] branch: $branch"

exit 0
