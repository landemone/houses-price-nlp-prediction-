from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Tuple

import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder, OneHotEncoder, StandardScaler

from .config import PreprocessConfig


def load_dataset(filepath: str | Path) -> pd.DataFrame:
    return pd.read_csv(filepath)


def compute_data_fingerprint(filepath: str | Path) -> str:
    path = Path(filepath)
    hasher = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def clean_text(text: str) -> str:
    if pd.isna(text):
        return ""
    text = str(text).lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s.,;:!?'-]", "", text)
    return text.strip()


def _parse_experience(value: str) -> Tuple[float | None, float | None]:
    if pd.isna(value):
        return None, None
    matches = re.findall(r"(\d+)", str(value))
    if len(matches) >= 2:
        return float(matches[0]), float(matches[1])
    if len(matches) == 1:
        return float(matches[0]), float(matches[0])
    return None, None


def _parse_salary_midpoint(value: str) -> float | None:
    if pd.isna(value):
        return None
    matches = re.findall(r"\$(\d+)K", str(value))
    if len(matches) >= 2:
        low = float(matches[0]) * 1000
        high = float(matches[1]) * 1000
        return (low + high) / 2
    if len(matches) == 1:
        return float(matches[0]) * 1000
    return None


def bin_salary_range(
    df: pd.DataFrame, target_col: str, n_bins: int
) -> Tuple[pd.Series, LabelEncoder, list[str]]:
    midpoints = df[target_col].apply(_parse_salary_midpoint)
    binned_raw = pd.cut(midpoints, bins=n_bins)
    labels = []
    for interval in sorted(binned_raw.cat.categories):
        low_k = int(interval.left / 1000)
        high_k = int(interval.right / 1000)
        labels.append(f"${low_k}K-${high_k}K")
    binned = pd.cut(midpoints, bins=n_bins, labels=labels)
    le = LabelEncoder()
    encoded = le.fit_transform(binned.astype(str))
    return pd.Series(encoded, index=df.index), le, labels


def prepare_features(
    df: pd.DataFrame, config: PreprocessConfig
) -> pd.DataFrame:
    df = df.copy()

    if config.sample_size and len(df) > config.sample_size:
        df = df.sample(n=config.sample_size, random_state=42).reset_index(drop=True)

    if config.text_col in df.columns:
        df["text_clean"] = df[config.text_col].apply(clean_text)

    if "Experience" in df.columns:
        parsed = df["Experience"].apply(_parse_experience)
        df["experience_min"] = parsed.apply(lambda x: x[0])
        df["experience_max"] = parsed.apply(lambda x: x[1])

    if config.target_col in df.columns:
        df["salary_midpoint"] = df[config.target_col].apply(_parse_salary_midpoint)
        df = df.dropna(subset=["salary_midpoint"])

    for col in ["latitude", "longitude", "Company Size"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    for col in config.numeric_cols:
        if col in df.columns:
            if config.fill_strategy == "median":
                df[col] = df[col].fillna(df[col].median())

    return df.reset_index(drop=True)


def get_numeric_features(
    df: pd.DataFrame, config: PreprocessConfig
) -> Tuple[np.ndarray, StandardScaler]:
    available_cols = [c for c in config.numeric_cols if c in df.columns]
    scaler = StandardScaler()
    numeric_scaled = scaler.fit_transform(df[available_cols].values)
    return numeric_scaled, scaler


def get_categorical_features(
    df: pd.DataFrame, config: PreprocessConfig
) -> Tuple[np.ndarray, OneHotEncoder]:
    available_cols = [c for c in config.categorical_cols if c in df.columns]
    if not available_cols:
        return np.empty((len(df), 0)), OneHotEncoder()
    encoder = OneHotEncoder(sparse_output=False, handle_unknown="ignore")
    cat_encoded = encoder.fit_transform(df[available_cols].fillna("Unknown"))
    return cat_encoded, encoder