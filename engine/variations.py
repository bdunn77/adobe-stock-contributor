"""Portfolio-wide variation planning for Adobe Stock concepts.

Each concept carries a scene, several subjects and several treatments. One
variation combines one subject with one treatment, so a concept can yield nine
distinct images instead of the same two prompts every run.

Uniqueness is judged across the whole portfolio, not a single batch: Adobe
compares every new image with the contributor's existing work, so a later batch
must not repeat an earlier batch's scenes or titles.
"""
from __future__ import annotations

from pathlib import Path

from engine import concepts as concept_bank
from engine import metadata
from engine import variation_pool


def variation_index_from_filename(filename) -> int | None:
    """The variation number a stored filename encodes, when it has one."""
    stem = Path(str(filename)).stem
    tail = stem.rsplit("_", 1)[-1]
    return int(tail) if tail.isdigit() else None


def _combos(scene, subjects, treatments):
    """Cross product of subjects and treatments, subjects cycling fastest."""
    out = []
    for treatment in treatments:
        for subject in subjects:
            out.append({"scene": scene, "subject": subject, "treatment": treatment})
    return out


def concept_variations(concept_id: str, pool_entry: dict | None = None) -> list[dict]:
    """Every distinct subject/treatment combination for a concept.

    Subjects cycle fastest, so the first variations are always different
    combinations rather than the same subject repeated with new lighting.

    When ``pool_entry`` carries extra AI-written subjects and treatments they
    are included, and every combination uses the index it was first assigned.
    Indexes are never renumbered: a generated image records its variation
    number, so renumbering would silently re-describe files already on disk.
    The built-in nine keep indexes 1..9 in their existing order, and grown
    combinations continue after them.
    """
    axes = concept_bank.variation_axes(concept_id)
    scene = axes.get("scene") or ""
    subjects = list(axes.get("subjects") or [])
    treatments = list(axes.get("treatments") or [])
    if not subjects or not treatments:
        return []

    builtin = _combos(scene, subjects, treatments)
    if not pool_entry:
        for offset, item in enumerate(builtin, start=1):
            item["index"] = offset
        return builtin

    assigned = pool_entry.get("assigned")
    if assigned is None:
        # Keep the very dict stored on the entry. Replacing an empty dict with
        # a fresh one would silently discard every index assigned while
        # planning, so the registry would never grow and the pool file would
        # always look empty.
        assigned = {}
        pool_entry["assigned"] = assigned
    for pair in pool_entry.get("subjects") or []:
        if isinstance(pair, (list, tuple)) and len(pair) > 1:
            subjects.append(list(pair))
    for pair in pool_entry.get("treatments") or []:
        if isinstance(pair, (list, tuple)) and len(pair) > 1:
            treatments.append(list(pair))

    out = []
    for item in _combos(scene, subjects, treatments):
        key = variation_pool.combination_key(item["subject"][0], item["treatment"][0])
        index = assigned.get(key)
        if index is None:
            # Not registered yet: take the next number after every index in
            # use, so no variation already written to disk is renumbered and a
            # grown combination can never collide with a built-in one.
            index = variation_pool.next_index_for(pool_entry)
            assigned[key] = index
        item["index"] = int(index)
        out.append(item)
    out.sort(key=lambda item: item["index"])
    return out


def variation_prompt(concept: dict, variation: dict) -> str:
    """Compose the full generation prompt for one variation."""
    scene = str(variation.get("scene") or "").strip().rstrip(".")
    subject = variation.get("subject") or []
    treatment = variation.get("treatment") or []
    if not scene or not subject:
        return ""
    parts = [scene + ".", "Featuring " + str(subject[0]) + "."]
    if treatment:
        parts.append(str(treatment[0]).rstrip(".") + ".")
    return " ".join(parts)


def variation_title(concept: dict, variation: dict, title_max_chars: int = 70) -> str:
    """Compose a descriptive, image-specific title for one variation."""
    subject = variation.get("subject") or []
    treatment = variation.get("treatment") or []
    subject_text = str(subject[1] if len(subject) > 1 else subject[0]).strip()
    treatment_text = str(treatment[1] if len(treatment) > 1 else "").strip()
    composed = " ".join(part for part in (subject_text, treatment_text) if part)
    if not composed:
        composed = concept.get("title") or concept.get("id") or "untitled"
    composed = composed[:1].upper() + composed[1:]
    return metadata.clean_title(composed, title_max_chars)


def usage_from_manifests(manifests) -> dict:
    """Variations and titles already used anywhere in the portfolio."""
    by_concept: dict[str, set] = {}
    titles: set = set()
    for manifest in manifests:
        for row in (manifest or {}).get("rows", []):
            concept_id = row.get("concept")
            if not concept_id:
                continue
            index = variation_index_from_filename(row.get("filename"))
            if index is None:
                try:
                    index = int(row.get("variation") or 0)
                except (TypeError, ValueError):
                    index = 0
            if index:
                by_concept.setdefault(concept_id, set()).add(index)
            title = str(row.get("title") or "").strip()
            if title:
                titles.add(title.lower())
    return {"by_concept": by_concept, "titles": titles}


def choose_variations(concept: dict, variations: list, per_concept: int,
                      taken_indexes: set, taken_titles: set,
                      title_max_chars: int = 70):
    """Pick fresh variations, preferring unused indexes and unused titles."""
    warnings: list = []
    if not variations:
        prompts = concept.get("prompts") or [""]
        titles = concept.get("titles") or []
        chosen: list = []
        for index in range(1, per_concept + 1):
            chosen.append({
                "index": index,
                "prompt": prompts[(index - 1) % len(prompts)],
                "title": titles[(index - 1) % len(titles)] if titles else None,
                "reused": index in taken_indexes,
            })
        return chosen, warnings

    fresh = [v for v in variations if v["index"] not in taken_indexes]
    if len(fresh) < per_concept:
        warnings.append(
            "only " + str(len(fresh)) + " unused variation(s) left; earlier ones are reused, "
            "which Adobe may treat as a near duplicate"
        )
    pool = fresh or list(variations)
    chosen = []
    picked: set = set()
    for variation in pool:
        if len(chosen) >= per_concept:
            break
        if variation_title(concept, variation, title_max_chars).lower() in taken_titles:
            continue
        chosen.append(dict(variation, reused=variation["index"] in taken_indexes))
        picked.add(variation["index"])
    for variation in pool:
        if len(chosen) >= per_concept:
            break
        if variation["index"] in picked:
            continue
        chosen.append(dict(variation, reused=variation["index"] in taken_indexes))
        picked.add(variation["index"])
    for variation in variations:
        if len(chosen) >= per_concept:
            break
        if variation["index"] in picked:
            continue
        chosen.append(dict(variation, reused=True))
        picked.add(variation["index"])
    return chosen, warnings
