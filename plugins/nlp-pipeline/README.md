# nlp-pipeline — Claude Code plugin

Distribution layer (Layer 5) of the Agent Development Kit applied to the
`houses-price-nlp-prediction` project. Installing this plugin gives a
Claude Code instance the full set of capabilities defined by the other
four layers in a single command.

## What ships with this plugin

| Layer | Component | Path |
|------:|-----------|------|
| 2. Skills | `dataset-eda`, `prose-prompt-tuning`, `embedding-cache`, `strategy-compare` | `.claude/skills/*` |
| 3. Hooks | PreToolUse / PostToolUse / SessionStart / Stop / SubagentStop | `.claude/settings.json` + `.claude/hooks/*.sh` |
| 4. Subagents | `data-explorer`, `ml-evaluator`, `prompt-engineer`, `notebook-reviewer`, `pipeline-explorer` | `.claude/agents/*.md` |
| ↳ Commands | `/run-pipeline`, `/compare-strategies`, `/cache-stats`, `/eda` | `.claude/commands/*.md` |

Layer 1 (`CLAUDE.md`) is **not** redistributed — it is project-specific
constitution that lives at the repo root.

## Install (team)

From any clone of the repo:

```bash
# The .claude/ directory and root CLAUDE.md are checked in, so a clone
# already has all five layers. No additional install step needed.
```

From a marketplace (future):

```bash
claude plugin install nlp-pipeline
```

## Quick start

```text
/eda jobs                       # profile the jobs dataset
/run-pipeline hybrid --no-llm   # local hybrid run, no OpenAI calls
/run-pipeline both              # full Hybrid vs Unified, needs OPENAI_API_KEY
/compare-strategies             # refresh README results section
/cache-stats                    # inspect outputs/cache/
```
