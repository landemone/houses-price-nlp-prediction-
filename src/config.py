from __future__ import annotations

from dataclasses import asdict, dataclass, field, is_dataclass
import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


@dataclass
class PreprocessConfig:
    numeric_cols: list[str] = field(
        default_factory=lambda: [
            "latitude", "longitude", "Company Size",
            "experience_min", "experience_max",
        ]
    )
    categorical_cols: list[str] = field(
        default_factory=lambda: [
            "Work Type", "Qualifications", "Role",
        ]
    )
    text_col: str = "Job Description"
    target_col: str = "Salary Range"
    sample_size: int = 3000
    salary_bins: int = 5
    fill_strategy: str = "median"


@dataclass
class EmbeddingConfig:
    model: str = "text-embedding-3-small"
    batch_size: int = 100


@dataclass
class ProseConfig:
    model: str = field(
        default_factory=lambda: os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    )
    temperature: float = 0.3
    max_tokens: int = 200
    system_prompt: str = (
        "You are a job market analyst. Generate concise job summaries in English."
    )


@dataclass
class ModelConfig:
    test_size: float = 0.2
    random_state: int = 42
    classifier: str = "logistic"  # "logistic" or "xgboost"
    max_iter: int = 1000
    C: float = 1.0


@dataclass
class CacheConfig:
    enabled: bool = True
    dir: str = "outputs/cache"


@dataclass
class LLMConfig:
    enabled: bool = True
    api_key: Optional[str] = field(
        default_factory=lambda: os.getenv("OPENAI_API_KEY")
    )
    base_url: Optional[str] = field(
        default_factory=lambda: os.getenv("OPENAI_BASE_URL")
    )
    organization: Optional[str] = field(
        default_factory=lambda: os.getenv("OPENAI_ORG")
    )
    project: Optional[str] = field(
        default_factory=lambda: os.getenv("OPENAI_PROJECT")
    )


@dataclass
class ReportConfig:
    report_path: str = "outputs/report.md"
    save_embeddings: bool = False


@dataclass
class PipelineConfig:
    input_file: str = "data/raw/job_descriptions.csv"
    output_dir: str = "outputs"
    strategy: str = "both"
    preprocess: PreprocessConfig = field(default_factory=PreprocessConfig)
    embedding: EmbeddingConfig = field(default_factory=EmbeddingConfig)
    prose: ProseConfig = field(default_factory=ProseConfig)
    model: ModelConfig = field(default_factory=ModelConfig)
    cache: CacheConfig = field(default_factory=CacheConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)
    report: ReportConfig = field(default_factory=ReportConfig)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _merge_dataclass(obj: Any, overrides: Dict[str, Any]) -> Any:
    for key, value in overrides.items():
        if not hasattr(obj, key):
            continue
        current = getattr(obj, key)
        if is_dataclass(current) and isinstance(value, dict):
            _merge_dataclass(current, value)
        else:
            setattr(obj, key, value)
    return obj


def load_config(path: Optional[str] = None) -> PipelineConfig:
    config = PipelineConfig()
    if path:
        path_obj = Path(path)
        if not path_obj.exists():
            raise FileNotFoundError(f"Config file not found: {path}")
        with path_obj.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            _merge_dataclass(config, data)
    return config


def update_config(
    config: PipelineConfig,
    input_file: Optional[str] = None,
    output_dir: Optional[str] = None,
    strategy: Optional[str] = None,
    no_cache: bool = False,
    no_llm: bool = False,
) -> PipelineConfig:
    if input_file:
        config.input_file = input_file
    if output_dir:
        config.output_dir = output_dir
    if strategy:
        config.strategy = strategy
    if no_cache:
        config.cache.enabled = False
    if no_llm:
        config.llm.enabled = False
    return config