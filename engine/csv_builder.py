"""Build Adobe Stock contributor upload CSV files.

Exact header (must match Adobe's sample CSV):
    Filename,Title,Keywords,Category,Releases

Limits enforced:
    * UTF-8, .csv extension
    * max 5000 rows per file
    * keep under ~1 MB (Adobe rejects larger files)
"""

from __future__ import annotations

import csv
import os

HEADER = ["Filename", "Title", "Keywords", "Category", "Releases"]


def write_csv(rows, out_path, max_rows=5000, max_bytes=950_000) -> dict:
    """Write rows to an Adobe Stock CSV, splitting files if limits are hit.

    rows: iterable of dicts with keys filename,title,keywords,category,releases
    Returns a summary dict with the written file paths and row counts.
    """
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    base, ext = os.path.splitext(out_path)

    written = []
    batch: list[list[str]] = []
    batch_rows = 0
    part = 1

    def flush():
        nonlocal batch, batch_rows, part
        if not batch:
            return
        target = out_path if part == 1 else f"{base}_part{part}{ext}"
        with open(target, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh, quoting=csv.QUOTE_MINIMAL)
            writer.writerow(HEADER)
            writer.writerows(batch)
        written.append({"path": target, "rows": len(batch),
                        "bytes": os.path.getsize(target)})
        part += 1
        batch = []
        batch_rows = 0

    for row in rows:
        keywords = row.get("keywords") or []
        if isinstance(keywords, str):
            kw = keywords
        else:
            kw = ", ".join(str(k) for k in keywords)
        line = [
            row.get("filename", ""),
            row.get("title", ""),
            kw,
            str(row.get("category", "")),
            row.get("releases", "") or "",
        ]
        # Rough size guard so a single file stays under Adobe's 1 MB ceiling.
        approx = len(",".join(line)) + 2
        if batch and (len(batch) >= max_rows or
                      _batch_bytes(batch) + approx > max_bytes):
            flush()
        batch.append(line)
        batch_rows += 1
    flush()

    return {"files": written, "total_rows": sum(w["rows"] for w in written)}


def _batch_bytes(batch) -> int:
    return sum(len(",".join(r)) + 2 for r in batch)
