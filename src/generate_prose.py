from __future__ import annotations

from typing import List

import pandas as pd
from openai import OpenAI
from tqdm import tqdm

from .config import ProseConfig


def _build_prompt(row_data: dict) -> str:
    return (
        "Convert these job posting attributes into 2-3 concise sentences:\n"
        f"Job Title: {row_data.get('Job Title', 'N/A')}, "
        f"Role: {row_data.get('Role', 'N/A')}, "
        f"Experience: {row_data.get('Experience', 'N/A')}, "
        f"Qualifications: {row_data.get('Qualifications', 'N/A')}, "
        f"Work Type: {row_data.get('Work Type', 'N/A')}, "
        f"Location: {row_data.get('location', 'N/A')}, {row_data.get('Country', 'N/A')}, "
        f"Company Size: {row_data.get('Company Size', 'N/A')} employees, "
        f"Skills: {row_data.get('skills', 'N/A')}, "
        f"Benefits: {row_data.get('Benefits', 'N/A')}"
    )


def generate_prose_for_row(
    client: OpenAI, row_data: dict, config: ProseConfig
) -> str:
    prompt = _build_prompt(row_data)
    response = client.chat.completions.create(
        model=config.model,
        messages=[
            {"role": "system", "content": config.system_prompt},
            {"role": "user", "content": prompt},
        ],
        temperature=config.temperature,
        max_tokens=config.max_tokens,
    )
    return response.choices[0].message.content or ""


def generate_all_prose(
    client: OpenAI, df: pd.DataFrame, config: ProseConfig
) -> List[str]:
    prose_list: List[str] = []
    tabular_cols = [
        "Job Title", "Role", "Experience", "Qualifications",
        "Work Type", "location", "Country", "Company Size",
        "skills", "Benefits",
    ]

    for _, row in tqdm(df.iterrows(), total=len(df), desc="Generating prose"):
        row_data = {
            col: row.get(col, "N/A") for col in tabular_cols
        }
        prose = generate_prose_for_row(client, row_data, config)
        prose_list.append(prose)

    return prose_list


def create_unified_text(prose: str, description: str) -> str:
    parts = []
    if prose and prose.strip():
        parts.append(prose.strip())
    if description and description.strip():
        parts.append(description.strip())
    return " ".join(parts)
