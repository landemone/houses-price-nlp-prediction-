# CLAUDE.md — Memory Layer (Layer 1 of the Agent Development Kit)

This file is **always loaded, always active**: it is the constitution that
every Claude session in this repository inherits before any task begins.
Project-specific rules live here; user-global rules live at
`~/.claude/CLAUDE.md`.

---

## 1. Project identity

- **Name**: `houses-price-nlp-prediction`
- **Domain**: NLP-driven price/range prediction over tabular + free-text data.
- **Two use cases on the same modular pipeline**:
  1. Houses (regression) — predict `price` from EasyBroker listings.
  2. Jobs (classification, Reto III) — predict salary bin from job postings.
- **Two strategies** compared on every dataset:
  - **Hybrid**: text embedding ⊕ numeric ⊕ one-hot.
  - **Unified**: tabular → prose (LLM) → embedding only.
- **Stack**: Python ≥ 3.10, `pandas`, `scikit-learn`, `numpy`, `openai`,
  `python-dotenv`, `tqdm`.

## 2. Architecture rules

The pipeline is **configuration-driven** and respects strict layering:

```
config.py  →  preprocess.py  →  generate_embeddings.py
                              ↘                         ↘
                                generate_prose.py  →  train.py  →  evaluate.py  →  run_pipeline.py
                                                          ↑
                                                       cache.py
```

- **No side effects at import time.** Modules in `src/` must not read files,
  open the network, or call OpenAI on import. Everything goes through
  `run_pipeline.py` or a function call.
- **Single source of truth for parameters**: `PipelineConfig` dataclass in
  `src/config.py`. Never hard-code paths, model names, or hyperparameters
  elsewhere — extend the dataclass instead.
- **OpenAI access is lazy and centralized**: only `openai_client.build_openai_client`
  may instantiate `OpenAI(...)`. Cache misses are the only valid reason to
  call the API.
- **Cache layer is mandatory** for embeddings and prose. New artifacts must
  go through `CacheManager` with a deterministic `_cache_key(...)` derived
  from a dict hashed via `hash_dict`.
- **Determinism**: any `train_test_split`, shuffling, or sampling uses
  `ModelConfig.random_state` (default `42`).
- **Output contract**: `outputs/report.md`, `outputs/results.csv`,
  `outputs/cache/`, `outputs/model/`. Do not invent new top-level dirs.

## 3. Naming conventions

- Modules: `snake_case.py`, one responsibility per module (mirror the diagram).
- Public functions: `snake_case`, verbs (`prepare_features`, `train_classifier`).
- Dataclasses: `PascalCase`, suffix `Config` for configuration objects.
- Cache keys: `<prefix>_<sha256[:16]>` — never embed raw paths or PII.
- Strategy literals: exactly `"hybrid"`, `"unified"`, `"both"` — case-sensitive.
- Notebook filenames: `NN_topic.ipynb` with a zero-padded two-digit prefix.
- Figures: `reports/figures/<snake_case>.png`.

## 4. Test & quality expectations

- Before declaring a task done, run:
  - `python -m compileall src` — catches syntax regressions cheaply.
  - `python -m src.run_pipeline --strategy hybrid --no-llm` for any change
    that touches preprocess / embeddings / training (no API key required).
- Notebook edits: re-execute end-to-end only when explicitly requested;
  otherwise edit cells in place without stripping outputs.
- Never commit `.env`, `outputs/cache/`, or large `*.pkl` artifacts.
- Never commit code containing real API keys, even in examples — use
  `OPENAI_API_KEY` env reference.
- LLM calls in CI / agent runs require `LLM_CONFIG.enabled = False` unless
  the user has explicitly approved spend.

## 5. Repo map

```
houses-price-nlp-prediction/
├── CLAUDE.md                  ← Layer 1 (this file)
├── .claude/
│   ├── skills/                ← Layer 2 (knowledge)
│   ├── agents/                ← Layer 4 (delegation)
│   ├── commands/              ← slash commands (distributed by Layer 5)
│   └── settings.json          ← Layer 3 (hooks)
├── plugins/
│   └── nlp-pipeline/          ← Layer 5 (distribution)
├── src/                       ← pipeline code (see Architecture rules)
├── notebooks/                 ← exploratory analyses, do not contain pipeline logic
├── data/raw/                  ← READ-ONLY for agents; never `rm` or overwrite
├── reports/figures/           ← generated PNGs only
├── outputs/                   ← runtime artifacts (gitignored except report.md)
└── REQUIREMENTS.md            ← Reto III spec, treat as authoritative
```

## 6. Agent behaviour defaults

- Prefer editing `src/` modules over adding new ones; keep the diagram above
  intact.
- When asked to "compare strategies", always report Accuracy, F1 (weighted),
  F1 (macro), Precision, Recall — and confusion matrices when classification.
- When generating prose for the Unified strategy, pass through
  `generate_prose.py`; do not call the LLM directly from notebooks.
- Spanish is the primary language for narrative outputs (README, reports);
  code, identifiers, and docstrings stay in English.
