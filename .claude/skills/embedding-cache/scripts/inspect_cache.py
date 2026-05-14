"""List entries under outputs/cache/ with size and mtime."""
from __future__ import annotations

import datetime as dt
from pathlib import Path


def main() -> None:
    cache_dir = Path("outputs/cache")
    if not cache_dir.exists():
        print("No cache directory at outputs/cache/")
        return

    rows = []
    for p in sorted(cache_dir.rglob("*")):
        if p.is_file():
            stat = p.stat()
            rows.append(
                (
                    p.relative_to(cache_dir),
                    stat.st_size,
                    dt.datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
                )
            )

    total = sum(r[1] for r in rows)
    print(f"{'path':50s}  {'bytes':>12s}  mtime")
    print("-" * 90)
    for path, size, mtime in rows:
        print(f"{str(path):50s}  {size:>12d}  {mtime}")
    print("-" * 90)
    print(f"{len(rows)} files, {total / 1e6:.2f} MB total")


if __name__ == "__main__":
    main()
