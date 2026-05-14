# Agent Development Kit — 5-Layer Architecture

Map of how the layers in the diagram are realised in this repository.

```
┌─────────────────────────────────────────────────────────────────────┐
│ Layer 5 · Plugins · The Distribution Layer                          │
│   plugins/nlp-pipeline/plugin.json                                  │
│   Bundles skills + agents + hooks + commands for one-shot install.  │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────┴──────────────────────────────────────┐
│ Layer 4 · Subagents · The Delegation Layer                          │
│   .claude/agents/data-explorer.md       (read-only data triage)     │
│   .claude/agents/ml-evaluator.md        (training + metrics)        │
│   .claude/agents/prompt-engineer.md     (prose prompt A/B)          │
│   .claude/agents/notebook-reviewer.md   (notebook QA)               │
│   .claude/agents/pipeline-explorer.md   (fast code lookup)          │
│   Own context window. Results-only back to the parent.              │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────┴──────────────────────────────────────┐
│ Layer 3 · Hooks · The Guardrail Layer                               │
│   .claude/settings.json                                             │
│     PreToolUse  → protect_raw_data.sh   (block rm/mv on data/raw/)  │
│     PostToolUse → format_python.sh      (ruff/black on .py edits)   │
│     SessionStart → session_start.sh     (env + dataset status)      │
│     Stop / SubagentStop → stop_notify.sh (notification on done)     │
│   Deterministic. Not AI. Runs for every agent in this repo.         │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────┴──────────────────────────────────────┐
│ Layer 2 · Skills · The Knowledge Layer                              │
│   .claude/skills/dataset-eda/SKILL.md                               │
│   .claude/skills/prose-prompt-tuning/SKILL.md                       │
│   .claude/skills/embedding-cache/SKILL.md                           │
│   .claude/skills/strategy-compare/SKILL.md                          │
│   Auto-invoked by description matching. Carry templates + scripts.  │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────┴──────────────────────────────────────┐
│ Layer 1 · CLAUDE.md · The Memory Layer                              │
│   ./CLAUDE.md (project constitution — always loaded)                │
│   Architecture rules, naming conventions, test expectations,        │
│   repo map, agent behaviour defaults.                               │
└─────────────────────────────────────────────────────────────────────┘
```

## How the layers cooperate on a real task

> User: *"Mejora la prosa de la estrategia Unified y rerun the comparison."*

1. **Layer 1** — `CLAUDE.md` reminds the session that only `generate_prose.py`
   may call the LLM and `random_state=42` is fixed.
2. **Layer 2** — the `prose-prompt-tuning` skill auto-fires on the word
   "prosa" and loads variant prompts + an eval rubric.
3. **Layer 4** — the main agent delegates the A/B test to the
   `prompt-engineer` subagent (clean context, returns a diff only). Then
   it delegates the comparison rerun to `ml-evaluator`.
4. **Layer 3** — when `prompt-engineer` edits `src/config.py`, the
   PostToolUse hook runs `ruff format`. When `ml-evaluator` finishes, the
   SubagentStop hook notifies the user.
5. **Layer 5** — the whole stack is packaged in `plugins/nlp-pipeline/` so
   another teammate can clone or install it without reproducing the
   setup.

## External integration points (MCP)

The diagram's "MCP Servers" column maps to the GitHub MCP server already
provisioned for this session (`mcp__github__*`). Future external tools
(databases, vector stores) would attach at the same boundary without
changes to the five internal layers.
