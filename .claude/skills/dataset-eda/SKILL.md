---
name: dataset-eda
description: Run exploratory data analysis on the houses (`data/raw/houses_dataset.csv`) or jobs (`data/raw/job_descriptions.csv`) datasets. Auto-invoke when the user asks for EDA, dataset profiling, class distribution, missing-value audits, text-length histograms, or "explora el dataset" / "analiza los datos".
---

# Dataset EDA

## When this skill fires

The session router should match this skill whenever the user mentions any of:
- "EDA", "exploratory", "profile the dataset", "data quality"
- "class distribution", "salary distribution", "price distribution"
- "missing values", "nulls", "outliers"
- "text length", "description length", "tokens per row"
- Spanish: "explora", "analiza el dataset", "distribucion de clases"

## Loaded context (read these only when fired)

- `templates/eda_report.md` — standard report skeleton.
- `scripts/profile_dataset.py` — one-shot profiler the agent can run.

## Procedure

1. Identify dataset:
   - default to `data/raw/job_descriptions.csv` if user mentions jobs / salary / Reto III
   - default to `data/raw/houses_dataset.csv` if user mentions houses / price
2. Use `src.preprocess.load_dataset` — never reinvent CSV loading.
3. Report:
   - shape, dtypes
   - per-column null %
   - target distribution (binned via `bin_salary_range` for jobs)
   - text-column length stats (chars + word count) — save histogram to
     `reports/figures/<dataset>_lengths.png`
4. Fill `templates/eda_report.md` and write to `reports/eda_<dataset>.md`.

## Constraints

- Sample to `PreprocessConfig.sample_size` (3000) before plotting — never
  render 1.6M rows.
- Use the project's `matplotlib` defaults (no seaborn theme overrides).
- Do not modify `data/raw/` files.
