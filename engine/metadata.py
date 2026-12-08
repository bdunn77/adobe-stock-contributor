"""Adobe Stock title / keyword / filename generation with policy guards.

Rules enforced (from Adobe Stock contributor documentation):
  * Title  <= 70 characters (CSV requirement), no commas or special characters
  * Title must NOT contain 'generative AI' or prompt parameters
  * Keywords: 5..49, comma separated, ordered by relevance (first 10 weigh most)
  * Filename <= 30 characters including extension
  * No artist names, real people, fictional characters, brands, or
    'in the style of' phrasing anywhere in metadata.
"""

from __future__ import annotations

import hashlib
import re

_SPECIAL = re.compile(r"[^A-Za-z0-9 \-]")
_SPACE = re.compile(r"\s+")

# Function words that carry no meaning when a title is cut mid-sentence.
_TRAILING_WORDS = {
    "a", "an", "and", "as", "at", "beside", "but", "by", "for", "from",
    "in", "into", "near", "of", "on", "onto", "or", "over", "the", "to",
    "under", "with", "within",
}


def clean_title(text: str, max_chars: int = 70) -> str:
    """Normalise a title: strip commas/specials, collapse spaces, cap length."""
    text = text.strip().rstrip(".")
    text = text.replace(",", " ")
    text = _SPECIAL.sub("", text)
    text = _SPACE.sub(" ", text).strip()
    if len(text) > max_chars:
        cut = text[:max_chars]
        if " " in cut:
            cut = cut[: cut.rfind(" ")]
        text = cut.strip()
    # A cut can leave filler at the end ("...with the"), which reads as a
    # broken sentence in Adobe search, so trailing function words are removed.
    words = text.split(" ")
    while len(words) > 1 and words[-1].lower() in _TRAILING_WORDS:
        words.pop()
    return " ".join(words)


def normalise_keywords(keywords, max_keywords: int = 49) -> list[str]:
    """Lower-case, de-duplicate, order-preserving, capped."""
    out: list[str] = []
    seen: set[str] = set()
    for kw in keywords:
        kw = _SPACE.sub(" ", str(kw).strip().lower())
        kw = kw.replace(",", "")
        kw = _SPECIAL.sub("", kw)
        if not kw or kw in seen:
            continue
        seen.add(kw)
        out.append(kw)
    return out[:max_keywords]


def find_blocked(text: str, guards: dict) -> list[str]:
    """Return any blocked phrase/name/brand found in *text* (case-insensitive)."""
    low = text.lower()
    hits = []
    for key in ("blocked_phrases", "blocked_names", "blocked_brands"):
        for term in guards.get(key, []) or []:
            t = str(term).lower().strip()
            if not t:
                continue
            if re.search(r"\b" + re.escape(t) + r"\b", low):
                hits.append(term)
    return hits


PREFIX = "ads_"


def build_filename(concept_id: str, index: int, ext: str = "jpg",
                   max_chars: int = 30) -> str:
    """Stable, unique, <=30 char filename such as ads_workspace_minimal_01.jpg"""
    slug = re.sub(r"[^a-z0-9]+", "_", concept_id.lower()).strip("_")
    suffix = f"_{index:02d}"            # unique, must never be truncated away
    # the fixed prefix, suffix, dot and extension all count against the limit
    room = max_chars - len(PREFIX) - len(suffix) - len(ext) - 1
    if room < 8:
        raise ValueError(
            f"max_chars={max_chars} leaves no room for a unique filename")
    if len(slug) > room:
        # keep the name readable but guarantee uniqueness after truncation
        digest = hashlib.sha1(concept_id.encode("utf-8")).hexdigest()[:4]
        keep = room - len(digest) - 1
        slug = f"{slug[:keep].rstrip('_')}_{digest}"
    return f"{PREFIX}{slug}{suffix}.{ext}"


def build_metadata(concept: dict, index: int, guards: dict,
                   title_max_chars: int = 70, keyword_max: int = 49,
                   filename_max_chars: int = 30,
                   title_override: str | None = None) -> dict:
    """Produce the CSV row fields for one generated asset, policy-checked.

    ``title_override`` carries the title of the prompt variant this asset
    actually renders, so images from one concept do not share a title.
    """
    title = clean_title(title_override or concept["title"], title_max_chars)
    keywords = normalise_keywords(concept.get("keywords", []), keyword_max)

    warnings = []
    for field, value in (("title", title), ("keywords", " ".join(keywords))):
        hits = find_blocked(value, guards)
        if hits:
            warnings.append(f"blocked terms in {field}: {hits}")

    if not keywords:
        warnings.append("no keywords generated")
    elif len(keywords) < 5:
        warnings.append(f"only {len(keywords)} keywords, Adobe needs at least 5")

    return {
        "filename": build_filename(concept["id"], index, "jpg", filename_max_chars),
        "title": title,
        "keywords": keywords,
        "category": int(concept["category"]),
        "releases": "",
        "warnings": warnings,
    }
