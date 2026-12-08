"""Persistent pool of concept variations, including AI-grown ones.

The built-in concept bank ships nine variations per concept. This store keeps
any extra subjects and treatments written by a text model, plus the stable
index assigned to every subject/treatment combination ever planned.

Indexes are assigned on first sight and never renumbered. A filename and its
manifest row record the variation index, so renumbering would silently
re-describe images that were already generated and titled.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

POOL_FILENAME = "variation_pool.json"


def default_pool_path(app_dir: Path) -> Path:
    return Path(app_dir) / POOL_FILENAME


def empty_pool() -> dict:
    return {"version": 1, "concepts": {}}


def load_pool(path) -> dict:
    """Read the pool, tolerating a missing or damaged file."""
    path = Path(path)
    if not path.exists():
        return empty_pool()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError, UnicodeDecodeError):
        return empty_pool()
    if not isinstance(data, dict):
        return empty_pool()
    data.setdefault("version", 1)
    if not isinstance(data.get("concepts"), dict):
        data["concepts"] = {}
    return data


def save_pool(path, pool: dict) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(pool, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def concept_entry(pool: dict, concept_id: str) -> dict:
    """The mutable record for one concept, created on demand."""
    concepts = pool.setdefault("concepts", {})
    entry = concepts.setdefault(str(concept_id), {})
    entry.setdefault("subjects", [])
    entry.setdefault("treatments", [])
    entry.setdefault("assigned", {})
    entry.setdefault("next_index", 0)
    entry.setdefault("ai_calls", 0)
    return entry


def combination_key(subject_prompt, treatment_prompt) -> str:
    """Stable identity for one subject/treatment combination."""
    subject = " ".join(str(subject_prompt).split()).lower()
    treatment = " ".join(str(treatment_prompt).split()).lower()
    return subject + "|" + treatment


def ensure_baseline(entry: dict, combos) -> dict:
    """Register the built-in combinations once, keeping 1..N stable.

    Generated images record their variation number in the filename and the
    manifest, so renumbering a built-in combination would silently re-describe
    files that already exist. The baseline is therefore written first and any
    later combination continues after the highest index in use.
    """
    if entry.get("baseline_done"):
        return entry
    for item in combos or []:
        subject = item.get("subject") or []
        treatment = item.get("treatment") or []
        if not subject or not treatment:
            continue
        key = combination_key(subject[0], treatment[0])
        if key in entry["assigned"]:
            continue
        entry["assigned"][key] = next_index_for(entry)
    entry["baseline_done"] = True
    return entry


def assign_combinations(entry: dict) -> int:
    """Register every new subject/treatment pair, returning the new count.

    Each pair is one more usable variation, so ten new subjects and ten new
    treatments yield up to a hundred extra variations for that concept.
    """
    added = 0
    for subject in entry.get("subjects") or []:
        for treatment in entry.get("treatments") or []:
            if len(subject) < 2 or len(treatment) < 2:
                continue
            key = combination_key(subject[0], treatment[0])
            if key in entry["assigned"]:
                continue
            entry["assigned"][key] = next_index_for(entry)
            added += 1
    return added


def next_index_for(entry: dict) -> int:
    """The next unused variation number, and the only place one is handed out.

    Two paths register combinations: the built-in baseline and a newly grown
    suggestion. They must agree. Planning can register the built-in
    combinations before ``next_index`` has ever been set, so the highest
    number actually in use is authoritative. Deriving the number from
    ``next_index`` alone would hand a grown variation a number a built-in
    variation already holds, which would give two different images the same
    filename, manifest row and title.
    """
    assigned = entry.setdefault("assigned", {})
    highest_assigned = max([int(v) for v in assigned.values()] or [0])
    highest_seen = int(entry.get("next_index") or 0)
    index = max(highest_assigned, highest_seen) + 1
    entry["next_index"] = index
    return index


def stamp() -> str:
    return datetime.now().isoformat(timespec="seconds")


def pool_stats(pool: dict) -> dict:
    """Counts used for reporting, without planning anything."""
    concepts = pool.get("concepts") or {}
    return {
        "concepts": len(concepts),
        "subjects": sum(len(c.get("subjects") or []) for c in concepts.values()),
        "treatments": sum(len(c.get("treatments") or []) for c in concepts.values()),
        "assigned": sum(len(c.get("assigned") or {}) for c in concepts.values()),
        "ai_calls": sum(int(c.get("ai_calls") or 0) for c in concepts.values()),
    }
