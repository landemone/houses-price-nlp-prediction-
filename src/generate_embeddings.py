from __future__ import annotations

from typing import List

import numpy as np
from openai import OpenAI
from tqdm import tqdm

from .config import EmbeddingConfig


def generate_embeddings_batch(
    client: OpenAI, texts: List[str], config: EmbeddingConfig
) -> np.ndarray:
    all_embeddings: List[List[float]] = []

    for i in tqdm(
        range(0, len(texts), config.batch_size), desc="Generating embeddings"
    ):
        batch = texts[i : i + config.batch_size]
        batch = [
            t if t and t.strip() else "Sin descripcion disponible"
            for t in batch
        ]

        response = client.embeddings.create(
            input=batch,
            model=config.model,
        )
        batch_embeddings = [item.embedding for item in response.data]
        all_embeddings.extend(batch_embeddings)

    return np.array(all_embeddings)
