---
description: Run the full Hybrid + Unified pipeline end-to-end and report metrics.
argument-hint: "[hybrid|unified|both] [--no-llm] [--no-cache]"
allowed-tools: Bash, Read
---

You will run the NLP pipeline with the arguments provided after the slash
command. If no strategy is given, default to `both`.

1. Resolve the strategy from `$ARGUMENTS`. Valid values: `hybrid`,
   `unified`, `both`.
2. Execute:
   ```bash
   python -m src.run_pipeline --strategy <strategy> $EXTRA_FLAGS
   ```
3. Read `outputs/results.csv` and reply with the comparison table.
4. If `OPENAI_API_KEY` is missing and strategy needs Unified, stop and
   tell the user to set it (or rerun with `--no-llm` for hybrid only).

User arguments: $ARGUMENTS
