---
name: prose-prompt-tuning
description: Design, evaluate, and iterate on the LLM prompt used by the Unified strategy in `src/generate_prose.py` to convert tabular rows into narrative prose. Auto-invoke when the user asks to "improve the prose", "tune the system prompt", "make the unified strategy work better", "change GPT temperature", or mentions `ProseConfig`.
---

# Prose prompt tuning

## When this skill fires

- "prose prompt", "system prompt", "narrative generation", "unified strategy"
- "GPT-4o-mini settings", "temperature", "max_tokens"
- Spanish: "mejora el prompt", "afinar la prosa", "narrativa"

## Loaded context

- `templates/system_prompts.md` — A/B variants worth trying.
- `templates/eval_rubric.md` — how to judge prose quality.

## Procedure

1. Read current prompt from `src.config.ProseConfig.system_prompt`.
2. Propose at most **3 variants**; do not silently rewrite the prompt — show
   a diff and ask the user to choose.
3. For each variant, generate prose for **20 deterministic sample rows**
   (random_state=42) and store under `outputs/cache/prose_eval/<variant>.json`.
4. Compare downstream impact: rerun
   `python -m src.run_pipeline --strategy unified --no-cache` and report
   accuracy/F1 delta vs. the baseline already in `outputs/results.csv`.
5. Only persist the winning variant into `ProseConfig.system_prompt`.

## Constraints

- Always pass through `generate_prose.generate_all_prose`; never inline an
  OpenAI client.
- Cache the eval set so re-runs are deterministic.
- Never raise `temperature` above 0.7 — prose must remain factual.
- Stop and ask before spending more than $1 on the eval (≈ 1000 calls of
  `gpt-4o-mini` at current pricing).
