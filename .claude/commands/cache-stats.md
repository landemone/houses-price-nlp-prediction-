---
description: List embedding / prose cache entries with size and age.
allowed-tools: Bash
---

Run:

```bash
python .claude/skills/embedding-cache/scripts/inspect_cache.py
```

Then summarise: total entries, total MB, oldest entry, and whether
anything looks stale (older than 30 days or larger than 50 MB).
