from __future__ import annotations

import argparse
import json
import pickle
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from .cache import CacheManager, hash_dict
from .config import PipelineConfig, load_config, update_config
from .evaluate import evaluate_model, get_classification_report
from .generate_embeddings import generate_embeddings_batch
from .generate_prose import create_unified_text, generate_all_prose
from .openai_client import build_openai_client
from .preprocess import (
    bin_salary_range,
    compute_data_fingerprint,
    get_categorical_features,
    get_numeric_features,
    load_dataset,
    prepare_features,
)
from .train import train_classifier

from openai import OpenAI


def _cache_key(prefix: str, *parts: str) -> str:
    """Build a short, filesystem-safe cache key by hashing the composite."""
    import hashlib
    composite = "_".join(parts)
    short_hash = hashlib.sha256(composite.encode()).hexdigest()[:16]
    return f"{prefix}_{short_hash}"


def _save_pickle(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        pickle.dump(obj, f)


def _write_json(path: Path, data: Dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=True), encoding="utf-8")


def _build_report(
    report_path: Path,
    num_samples: int,
    num_classes: int,
    class_labels: list[str],
    strategy: str,
    results: List[Dict[str, Any]],
    config_dict: Dict,
    classification_reports: Dict[str, str],
) -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines: List[str] = []
    lines.append("# Job Salary Range NLP Classification Report")
    lines.append("")
    lines.append(f"- Generated: {now}")
    lines.append(f"- Samples: {num_samples}")
    lines.append(f"- Classes: {num_classes} ({', '.join(class_labels)})")
    lines.append(f"- Strategy: {strategy}")
    lines.append("")
    lines.append("## Results")
    lines.append("")

    for r in results:
        lines.append(f"### {r['strategy']}")
        lines.append(f"- Accuracy: {r['accuracy']:.2f}%")
        lines.append(f"- F1 (weighted): {r['f1_weighted']:.4f}")
        lines.append(f"- F1 (macro): {r['f1_macro']:.4f}")
        lines.append(f"- Precision: {r['precision']:.4f}")
        lines.append(f"- Recall: {r['recall']:.4f}")
        lines.append(f"- Feature Dimensions: {r['dimensions']}")
        lines.append("")

        strat_key = r["strategy"]
        if strat_key in classification_reports:
            lines.append("#### Classification Report")
            lines.append("```")
            lines.append(classification_reports[strat_key])
            lines.append("```")
            lines.append("")

    if len(results) == 2:
        diff = results[0]["accuracy"] - results[1]["accuracy"]
        winner = results[0]["strategy"] if results[0]["accuracy"] > results[1]["accuracy"] else results[1]["strategy"]
        lines.append("## Comparison")
        lines.append(f"- Winner: {winner}")
        lines.append(f"- Accuracy difference: {abs(diff):.2f} percentage points")
        lines.append("")

    lines.append("## Config")
    lines.append("```json")
    lines.append(json.dumps(config_dict, indent=2, ensure_ascii=True))
    lines.append("```")

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")


def _build_client(config: PipelineConfig) -> OpenAI:
    print("Initializing OpenAI client...")
    return build_openai_client(
        api_key=config.llm.api_key,
        base_url=config.llm.base_url,
        organization=config.llm.organization,
        project=config.llm.project,
    )


def run_pipeline(
    config_path: Optional[str] = None,
    input_file: Optional[str] = None,
    output_dir: Optional[str] = None,
    strategy: Optional[str] = None,
    no_cache: bool = False,
    no_llm: bool = False,
) -> None:
    from dotenv import load_dotenv
    load_dotenv()

    config = load_config(config_path)
    update_config(
        config,
        input_file=input_file,
        output_dir=output_dir,
        strategy=strategy,
        no_cache=no_cache,
        no_llm=no_llm,
    )

    input_path = Path(config.input_file)
    output_path = Path(config.output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    cache = CacheManager(config.cache.dir, enabled=config.cache.enabled)

    fingerprint = compute_data_fingerprint(input_path)

    # --- Step 1: Preprocess ---
    print("Step 1: Preprocessing data...")
    preprocess_key = _cache_key(
        "preprocess", fingerprint, hash_dict(asdict(config.preprocess))
    )
    if cache.exists(preprocess_key):
        print("  [CACHE HIT] Loading preprocessed data")
        cached = cache.load(preprocess_key)
        df = cached["df"]
        numeric_scaled = cached["numeric_scaled"]
        scaler = cached["scaler"]
        cat_encoded = cached["cat_encoded"]
        cat_encoder = cached["cat_encoder"]
        y = cached["y"]
        label_encoder = cached["label_encoder"]
        salary_labels = cached["salary_labels"]
    else:
        df_raw = load_dataset(input_path)
        df = prepare_features(df_raw, config.preprocess)
        numeric_scaled, scaler = get_numeric_features(df, config.preprocess)
        cat_encoded, cat_encoder = get_categorical_features(df, config.preprocess)
        y, label_encoder, salary_labels = bin_salary_range(
            df, config.preprocess.target_col, config.preprocess.salary_bins
        )
        cache.save(preprocess_key, {
            "df": df,
            "numeric_scaled": numeric_scaled,
            "scaler": scaler,
            "cat_encoded": cat_encoded,
            "cat_encoder": cat_encoder,
            "y": y,
            "label_encoder": label_encoder,
            "salary_labels": salary_labels,
        })

    y_array = y.values if hasattr(y, "values") else np.array(y)
    num_classes = len(salary_labels)
    print(f"  Dataset: {len(df)} samples, {num_classes} salary classes")

    descriptions = (
        df["text_clean"].tolist() if "text_clean" in df.columns else [""] * len(df)
    )

    run_hybrid = config.strategy in ("hybrid", "both")
    run_unified = config.strategy in ("unified", "both")

    # --- Lazy OpenAI client ---
    client: Optional[OpenAI] = None

    def get_client() -> OpenAI:
        nonlocal client
        if client is None:
            client = _build_client(config)
        return client

    # --- Step 2: Embeddings for Job Description ---
    embeddings_desc = None
    if run_hybrid:
        print("Step 2: Generating Job Description embeddings...")
        emb_key = _cache_key(
            "emb_desc", fingerprint, hash_dict(asdict(config.embedding)),
            str(config.preprocess.sample_size),
        )
        if cache.exists(emb_key):
            print("  [CACHE HIT] Loading description embeddings")
            embeddings_desc = cache.load(emb_key)
        else:
            embeddings_desc = generate_embeddings_batch(
                get_client(), descriptions, config.embedding
            )
            cache.save(emb_key, embeddings_desc)
        print(f"  Embeddings shape: {embeddings_desc.shape}")

    # --- Step 3: Generate prose (if unified/both and LLM enabled) ---
    prose_list = None
    if run_unified:
        if config.llm.enabled:
            print("Step 3: Generating prose with LLM...")
            prose_key = _cache_key(
                "prose", fingerprint, hash_dict(asdict(config.prose)),
                str(config.preprocess.sample_size),
            )
            if cache.exists(prose_key):
                print("  [CACHE HIT] Loading prose")
                prose_list = cache.load(prose_key)
            else:
                prose_list = generate_all_prose(get_client(), df, config.prose)
                cache.save(prose_key, prose_list)
            print(f"  Generated prose for {len(prose_list)} rows")
        else:
            print("Step 3: LLM disabled, skipping prose generation")
            run_unified = False

    # --- Step 4: Unified embeddings ---
    embeddings_unified = None
    if run_unified and prose_list:
        print("Step 4: Generating unified text embeddings...")
        unified_texts = [
            create_unified_text(prose, desc)
            for prose, desc in zip(prose_list, descriptions)
        ]
        unified_emb_key = _cache_key(
            "emb_unified", fingerprint, hash_dict(asdict(config.embedding)),
            hash_dict(asdict(config.prose)), str(config.preprocess.sample_size),
        )
        if cache.exists(unified_emb_key):
            print("  [CACHE HIT] Loading unified embeddings")
            embeddings_unified = cache.load(unified_emb_key)
        else:
            embeddings_unified = generate_embeddings_batch(
                get_client(), unified_texts, config.embedding
            )
            cache.save(unified_emb_key, embeddings_unified)
        print(f"  Unified embeddings shape: {embeddings_unified.shape}")

    # --- Step 5: Train and evaluate ---
    all_results: List[Dict[str, Any]] = []
    classification_reports: Dict[str, str] = {}
    model_dir = output_path / "model"
    model_dir.mkdir(parents=True, exist_ok=True)

    if run_hybrid and embeddings_desc is not None:
        print("Step 5a: Training hybrid classifier...")
        X_hybrid = np.hstack([embeddings_desc, numeric_scaled, cat_encoded])

        train_key = _cache_key(
            "hybrid", fingerprint, hash_dict(asdict(config.model)),
            hash_dict(asdict(config.embedding)), str(config.preprocess.sample_size),
        )
        if cache.exists(train_key):
            print("  [CACHE HIT] Loading hybrid model")
            cached_model = cache.load(train_key)
            model_hybrid = cached_model["model"]
            metrics_hybrid = cached_model["metrics"]
            report_hybrid = cached_model["report"]
        else:
            X_train, X_test, y_train, y_test = train_test_split(
                X_hybrid, y_array,
                test_size=config.model.test_size,
                random_state=config.model.random_state,
                stratify=y_array,
            )
            model_hybrid = train_classifier(X_train, y_train, config.model)
            y_pred = model_hybrid.predict(X_test)
            metrics_hybrid = evaluate_model(y_test, y_pred)
            report_hybrid = get_classification_report(y_test, y_pred, salary_labels)
            cache.save(train_key, {
                "model": model_hybrid,
                "metrics": metrics_hybrid,
                "report": report_hybrid,
            })

        _save_pickle(model_dir / "model_hybrid.pkl", model_hybrid)
        strat_name = "Hybrid (Embeddings + Tabular)"
        all_results.append({
            "strategy": strat_name,
            "dimensions": X_hybrid.shape[1],
            **metrics_hybrid,
        })
        classification_reports[strat_name] = report_hybrid
        print(
            f"  Accuracy: {metrics_hybrid['accuracy']:.2f}% | "
            f"F1w: {metrics_hybrid['f1_weighted']:.4f} | "
            f"F1m: {metrics_hybrid['f1_macro']:.4f}"
        )

    if run_unified and embeddings_unified is not None:
        print("Step 5b: Training unified classifier...")
        X_unified = embeddings_unified

        train_key = _cache_key(
            "unified", fingerprint, hash_dict(asdict(config.model)),
            hash_dict(asdict(config.embedding)), hash_dict(asdict(config.prose)),
            str(config.preprocess.sample_size),
        )
        if cache.exists(train_key):
            print("  [CACHE HIT] Loading unified model")
            cached_model = cache.load(train_key)
            model_unified = cached_model["model"]
            metrics_unified = cached_model["metrics"]
            report_unified = cached_model["report"]
        else:
            X_train, X_test, y_train, y_test = train_test_split(
                X_unified, y_array,
                test_size=config.model.test_size,
                random_state=config.model.random_state,
                stratify=y_array,
            )
            model_unified = train_classifier(X_train, y_train, config.model)
            y_pred = model_unified.predict(X_test)
            metrics_unified = evaluate_model(y_test, y_pred)
            report_unified = get_classification_report(y_test, y_pred, salary_labels)
            cache.save(train_key, {
                "model": model_unified,
                "metrics": metrics_unified,
                "report": report_unified,
            })

        _save_pickle(model_dir / "model_unified.pkl", model_unified)
        strat_name = "Unified Text"
        all_results.append({
            "strategy": strat_name,
            "dimensions": embeddings_unified.shape[1],
            **metrics_unified,
        })
        classification_reports[strat_name] = report_unified
        print(
            f"  Accuracy: {metrics_unified['accuracy']:.2f}% | "
            f"F1w: {metrics_unified['f1_weighted']:.4f} | "
            f"F1m: {metrics_unified['f1_macro']:.4f}"
        )

    # --- Step 6: Save artifacts ---
    print("Step 6: Saving results...")
    _save_pickle(model_dir / "scaler.pkl", scaler)
    _save_pickle(model_dir / "label_encoder.pkl", label_encoder)

    config_dict = asdict(config)
    if config_dict.get("llm", {}).get("api_key"):
        config_dict["llm"]["api_key"] = None
    _write_json(model_dir / "config.json", config_dict)

    if all_results:
        pd.DataFrame(all_results).to_csv(output_path / "results.csv", index=False)

    if config.report.save_embeddings:
        emb_dir = output_path / "embeddings"
        emb_dir.mkdir(parents=True, exist_ok=True)
        if embeddings_desc is not None:
            np.save(emb_dir / "embeddings_desc.npy", embeddings_desc)
        if embeddings_unified is not None:
            np.save(emb_dir / "embeddings_unified.npy", embeddings_unified)

    _build_report(
        report_path=Path(config.report.report_path),
        num_samples=len(df),
        num_classes=num_classes,
        class_labels=salary_labels,
        strategy=config.strategy,
        results=all_results,
        config_dict=config_dict,
        classification_reports=classification_reports,
    )

    print("")
    print("Pipeline completed.")
    print(f"Outputs saved to: {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Job Salary Range NLP Classification Pipeline"
    )
    parser.add_argument("--config", help="Path to JSON config file", default=None)
    parser.add_argument("--input-file", help="Override input CSV path", default=None)
    parser.add_argument("--output-dir", help="Override output directory", default=None)
    parser.add_argument(
        "--strategy",
        help="Strategy: hybrid, unified, or both (default: both)",
        choices=["hybrid", "unified", "both"],
        default=None,
    )
    parser.add_argument("--no-cache", help="Disable caching", action="store_true")
    parser.add_argument("--no-llm", help="Disable LLM calls", action="store_true")
    args = parser.parse_args()

    run_pipeline(
        config_path=args.config,
        input_file=args.input_file,
        output_dir=args.output_dir,
        strategy=args.strategy,
        no_cache=args.no_cache,
        no_llm=args.no_llm,
    )


if __name__ == "__main__":
    main()