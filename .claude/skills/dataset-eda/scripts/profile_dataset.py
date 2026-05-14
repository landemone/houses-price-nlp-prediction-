"""One-shot EDA profiler for houses / jobs datasets.

Usage:
    python .claude/skills/dataset-eda/scripts/profile_dataset.py \\
        --dataset jobs --out reports/eda_jobs.md
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DATASETS = {
    "jobs": {
        "path": "data/raw/job_descriptions.csv",
        "text_col": "Job Description",
        "target_col": "Salary Range",
    },
    "houses": {
        "path": "data/raw/houses_dataset.csv",
        "text_col": "desc",
        "target_col": "price",
    },
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", choices=DATASETS.keys(), required=True)
    parser.add_argument("--out", default=None)
    parser.add_argument("--sample", type=int, default=3000)
    args = parser.parse_args()

    cfg = DATASETS[args.dataset]
    df = pd.read_csv(cfg["path"], nrows=args.sample if args.dataset == "jobs" else None)

    print(f"Shape: {df.shape}")
    print(df.dtypes)
    print("\nNull %:\n", (df.isna().mean() * 100).round(2))

    text = df[cfg["text_col"]].dropna().astype(str)
    lengths = text.str.len()
    print(f"\nText length — mean {lengths.mean():.0f}, p95 {lengths.quantile(0.95):.0f}")

    fig_dir = Path("reports/figures")
    fig_dir.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(8, 4))
    lengths.hist(bins=40)
    plt.title(f"{args.dataset} — text length (chars)")
    plt.xlabel("chars")
    plt.ylabel("count")
    out_fig = fig_dir / f"{args.dataset}_text_length.png"
    plt.savefig(out_fig, dpi=120, bbox_inches="tight")
    print(f"Saved {out_fig}")


if __name__ == "__main__":
    main()
