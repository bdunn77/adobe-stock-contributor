"""Grow a concept's variation pool with a text model.

The built-in concept bank ships nine variations per concept, which is far too
few for hundreds of images. A text model proposes new subjects and new
treatments for a concept; every new subject/treatment combination becomes
another valid variation, so a concept grows without a fixed ceiling.

Adobe's own rules constrain what may be proposed:
  * generic, fictional content only - no brands, real people, artists or
    characters, and no 'in the style of' phrasing
  * titles must stay inside the CSV character cap
So every suggestion is validated before it is stored, and rejected suggestions
are reported rather than silently kept.
"""
from __future__ import annotations

import json

from engine import metadata
from engine import variation_pool
from engine import variations

# Text models able to follow a JSON-only instruction. The configured model is
# used when the active provider serves it; otherwise the first available
# fallback keeps the feature working across Venice and Mordiem catalogues.
TEXT_MODEL_FALLBACKS = (
    "gemini-3-5-flash-lite",
    "gemini-3-6-flash",
    "openai-gpt-4o-mini-2024-07-18",
    "llama-3.3-70b",
)


def builtin_combinations(concept_id):
    """The built-in combinations, which keep their existing indexes."""
    return variations.concept_variations(concept_id)


def available_text_models(client):
    """Text model ids the provider serves, or an empty list if unreachable."""
    try:
        return [m.get("id") for m in client.models("text") if m.get("id")]
    except Exception:
        return []


def pick_text_model(client, config):
    """Configured text model when the provider serves it, else a fallback."""
    wanted = (config.get("text") or {}).get("model")
    available = available_text_models(client)
    if not available:
        # Let the real request surface any provider error rather than hiding it.
        return wanted
    if wanted and wanted in available:
        return wanted
    for candidate in TEXT_MODEL_FALLBACKS:
        if candidate in available:
            return candidate
    return available[0]


def _clean_phrase(text, max_chars):
    """Collapse whitespace and trim to a word boundary within the cap."""
    text = " ".join(str(text or "").split()).strip().strip(".,;:")
    if not text:
        return ""
    if len(text) > max_chars:
        cut = text[:max_chars]
        if " " in cut:
            cut = cut[: cut.rfind(" ")]
        text = cut.strip(" ,;:")
    return text


def build_messages(concept, count, title_max_chars):
    """Ask for JSON only, so the reply can be parsed without guesswork."""
    niche = concept.get("niche") or concept.get("id")
    keywords = ", ".join((concept.get("keywords") or [])[:12])
    system = (
        "You write stock-photography art direction. You reply with JSON only, "
        "no prose, no markdown fences."
    )
    user = (
        f"Concept: {niche}\n"
        f"Existing keywords: {keywords}\n\n"
        f"Propose {count} NEW subjects and {count} NEW treatments for this exact "
        "concept. A subject is the main thing shown; a treatment is how it is "
        "lit, framed or arranged. Every subject must combine sensibly with every "
        "treatment, because the pairs are used as separate image variations.\n\n"
        "Hard rules:\n"
        "- generic and fictional only: no brand names, logos, real people, "
        "artists, characters, currency, flags or government insignia\n"
        "- never write 'in the style of' or name anyone as an influence\n"
        "- no text, letters or numbers inside the described image\n"
        "- keep every phrase concrete and photographable\n"
        f"- 'prompt' phrases: short noun phrases, at most {title_max_chars} chars\n"
        "- 'title' phrases: the same idea written as natural title words, lower "
        f"case, at most {title_max_chars} chars, no commas\n\n"
        'Reply exactly as: {"subjects": [["prompt phrase", "title phrase"]], '
        '"treatments": [["prompt phrase", "title phrase"]]}'
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def extract_json(text):
    """Pull the JSON object out of a reply that may carry stray prose."""
    if not text:
        return None
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    try:
        data = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def _screen(pairs, guards, title_max_chars, existing_keys, seen_keys, label):
    """Validate raw pairs into (prompt, title) tuples, rejecting bad ones."""
    kept = []
    rejected = []
    if not isinstance(pairs, list):
        return kept, [label + " was not a list"]
    for item in pairs:
        if not isinstance(item, (list, tuple)) or len(item) < 2:
            rejected.append(label + " entry is not a [prompt, title] pair")
            continue
        prompt = _clean_phrase(item[0], 120)
        title = _clean_phrase(item[1], title_max_chars)
        if len(prompt) < 8:
            rejected.append(label + " prompt too short: " + repr(item[0])[:60])
            continue
        if len(title) < 8:
            rejected.append(label + " title too short: " + repr(item[1])[:60])
            continue
        hits = metadata.find_blocked(prompt + " " + title, guards)
        if hits:
            rejected.append(label + " blocked term " + str(hits) + " in " + title)
            continue
        key = variation_pool.combination_key(prompt, title)
        if key in seen_keys:
            rejected.append(label + " duplicated another suggestion: " + title)
            continue
        if key in existing_keys:
            rejected.append(label + " already exists: " + title)
            continue
        seen_keys.add(key)
        kept.append([prompt, title])
    return kept, rejected


def grow_concept(client, config, concept, pool, pool_path, log=lambda _m: None):
    """Ask the model for more subjects/treatments and store what survives."""
    concept_id = concept["id"]
    text_cfg = config.get("text") or {}
    compliance = config.get("compliance") or {}
    guards = config.get("metadata_guards") or {}
    title_max = int(text_cfg.get("title_phrase_max_chars", 46))
    count = int(text_cfg.get("suggestions_per_call", 8))
    ceiling = int(text_cfg.get("max_variations_per_concept", 400))

    entry = variation_pool.concept_entry(pool, concept_id)
    existing_keys = {variation_pool.combination_key(s[0], s[1])
                     for s in entry["subjects"] if len(s) > 1}
    existing_keys |= {variation_pool.combination_key(t[0], t[1])
                      for t in entry["treatments"] if len(t) > 1}

    # Baseline first, so the built-in variations keep their existing indexes
    # and already-generated images are never re-described.
    variation_pool.ensure_baseline(entry, builtin_combinations(concept_id))
    if len(entry["assigned"]) >= ceiling:
        return {"concept": concept_id, "added_subjects": 0, "added_treatments": 0,
                "new_combinations": 0, "rejected": [],
                "skipped": "at the " + str(ceiling) + " variation ceiling"}

    messages = build_messages(concept, count, title_max)
    reply = client.chat(
        text_cfg.get("model"),
        messages,
        temperature=float(text_cfg.get("temperature", 0.9)),
        max_tokens=int(text_cfg.get("max_tokens", 1600)),
    )
    data = extract_json(reply)
    if data is None:
        return {"concept": concept_id, "added_subjects": 0, "added_treatments": 0,
                "new_combinations": 0, "rejected": ["reply was not usable JSON"],
                "raw": str(reply)[:200]}

    seen = set()
    subjects, rej_s = _screen(data.get("subjects"), guards, title_max,
                              existing_keys, seen, "subject")
    treatments, rej_t = _screen(data.get("treatments"), guards, title_max,
                                existing_keys, seen, "treatment")

    for pair in subjects:
        entry["subjects"].append(pair)
    for pair in treatments:
        entry["treatments"].append(pair)
    entry["ai_calls"] = int(entry.get("ai_calls") or 0) + 1

    added = variation_pool.assign_combinations(entry)
    variation_pool.save_pool(pool_path, pool)
    log("  " + concept_id + ": +" + str(len(subjects)) + " subjects, +"
        + str(len(treatments)) + " treatments, " + str(added)
        + " new variation(s) registered")
    return {
        "concept": concept_id,
        "added_subjects": len(subjects),
        "added_treatments": len(treatments),
        "new_combinations": added,
        "rejected": rej_s + rej_t,
        "total_variations": len(entry["assigned"]),
    }


def grow(client, config, concept_ids, pool_path, log=lambda _m: None):
    """Grow several concepts, stopping early if the provider runs out of credit."""
    pool = variation_pool.load_pool(pool_path)
    text_cfg = config.get("text") or {}
    rounds = int(text_cfg.get("calls_per_concept", 1))
    results = []
    stopped = None
    stopped_reason = None
    for concept_id in concept_ids:
        try:
            concept = _concept_for(concept_id)
        except KeyError as exc:
            results.append({"concept": concept_id, "error": str(exc)})
            continue
        for _round in range(max(1, rounds)):
            try:
                summary = grow_concept(client, config, concept, pool, pool_path, log)
            except Exception as exc:
                name = type(exc).__name__
                results.append({"concept": concept_id, "error": name + ": " + str(exc)[:200]})
                if "CreditExhausted" in name:
                    stopped, stopped_reason = concept_id, "credits"
                elif name in ("IneligibleModelError", "VeniceError"):
                    # A rejected request fails identically for every concept, so
                    # repeating it across the whole selection only wastes time.
                    stopped, stopped_reason = concept_id, "rejected"
                break
            results.append(summary)
            if summary.get("skipped"):
                break
        if stopped:
            if stopped_reason == "credits":
                log("Stopped: the provider has no credit left for text generation.")
            else:
                log("Stopped: the provider rejected the text request, so the "
                    "remaining concepts were not attempted.")
            break
    return {"pool": str(pool_path), "stopped": stopped,
            "reason": stopped_reason, "results": results}


def _concept_for(concept_id):
    """Concept lookup with app overrides applied, imported lazily."""
    import workflow
    return workflow.get_concept(concept_id, workflow.load_overrides())
