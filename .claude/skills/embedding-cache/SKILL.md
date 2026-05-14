---
name: embedding-cache
description: Inspect, audit, or surgically invalidate the persistent pickle cache under `outputs/cache/` used by the embeddings and prose pipelines. Auto-invoke when the user mentions cache hits / misses, stale embeddings, "regenerar embeddings", "limpia cache", `CacheManager`, or pickle files under outputs.
---

# Embedding & prose cache

## When this skill fires

- "cache hit", "cache miss", "stale", "invalidate"
- "regenerate embeddings", "force recompute"
- Spanish: "limpia cache", "borra cache", "regenera embeddings"

## Loaded context

- `scripts/inspect_cache.py` — list cache entries with size + age.

## Procedure

1. **Inspect first, delete second.** Run `inspect_cache.py` and show the
   user a table of entries before removing anything.
2. To invalidate a single strategy, remove only the matching prefix:
   - embeddings: `outputs/cache/emb_*`
   - prose: `outputs/cache/prose_*`
3. To force a full recompute, run the pipeline with `--no-cache` instead of
   deleting files — the cache will be repopulated automatically.
4. After modifying `PreprocessConfig.sample_size`, `EmbeddingConfig.model`,
   or `ProseConfig.system_prompt`, embeddings/prose **must** be re-keyed;
   `_cache_key` already hashes these via `hash_dict`, so verify the hash
   changes rather than deleting files manually.

## Constraints

- Never `rm -rf outputs/cache/` without explicit user confirmation — these
  files cost real money to regenerate.
- Never commit anything under `outputs/cache/` to git.
- Treat the cache as opaque (pickle); only inspect via the provided script.
