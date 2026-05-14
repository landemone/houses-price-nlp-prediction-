---
name: strategy-compare
description: Run the Hybrid vs Unified comparison end-to-end and produce the canonical comparison table + confusion matrices that match the README. Auto-invoke when the user asks to "compare strategies", "rerun the comparison", "regenera el reporte", "qué estrategia gana", or asks for accuracy/F1/precision/recall across strategies.
---

# Strategy comparison (Hybrid vs Unified)

## When this skill fires

- "compare", "comparison", "which is better", "ganador"
- "hybrid vs unified", "estrategia ganadora"
- "rerun report", "regenerate report.md", "actualiza el README"

## Loaded context

- `templates/comparison_section.md` — markdown block format used by README.

## Procedure

1. Run:
   ```bash
   python -m src.run_pipeline --strategy both
   ```
   (require `OPENAI_API_KEY` for the Unified strategy; otherwise fall back
   to `--strategy hybrid --no-llm` and warn the user that Unified is
   skipped.)
2. Parse `outputs/results.csv` and produce:
   - the comparison table (Accuracy, F1-weighted, F1-macro, Precision, Recall, dims)
   - per-strategy classification reports
   - confusion matrices into `reports/figures/`:
     - `confusion_matrix_hybrid.png`
     - `confusion_matrix_unified.png`
     - `confusion_matrices_side_by_side.png`
3. Write the result block by filling `templates/comparison_section.md` and
   replace the `Resultados` section in `README.md`. Diff before saving.
4. Always declare a winner per metric and an overall winner (highest
   weighted F1 wins ties broken by accuracy).

## Constraints

- Do not change `ModelConfig.random_state` — the README numbers depend on
  it.
- Do not commit `outputs/cache/`; only `reports/figures/*.png`,
  `outputs/report.md`, `outputs/results.csv` are tracked.
- Round percentages to 2 decimals, floats to 4 decimals — match README.
