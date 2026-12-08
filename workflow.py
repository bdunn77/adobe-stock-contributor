from __future__ import annotations

import io
import json
import os
import re
import threading
import time
from copy import deepcopy
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Callable

import yaml

from engine import concepts as concept_bank
from engine import ai_variations, csv_builder, imaging, metadata
from engine import variation_pool, variations
from engine.venice_image_client import (
    CreditExhaustedError,
    IneligibleModelError,
    VeniceError,
    VeniceImageClient,
)

APP_DIR = Path(__file__).resolve().parent
CONFIG_PATH = APP_DIR / "config.yaml"
OVERRIDES_PATH = APP_DIR / "concept_overrides.json"
POOL_PATH = APP_DIR / "variation_pool.json"


def variation_pool_path() -> Path:
    """Where AI-grown subjects and treatments live between runs."""
    return POOL_PATH


def load_variation_pool() -> dict:
    return variation_pool.load_pool(POOL_PATH)


def save_variation_pool(pool: dict) -> Path:
    """Persist the pool, including any variation index assigned while planning.

    Planning registers a genuinely new combination with a fresh index, so the
    pool is written back to keep that number stable for every later run.
    """
    return variation_pool.save_pool(POOL_PATH, pool)


def variation_pool_stats() -> dict:
    """Counts for the UI: how many variations exist and how many are taken."""
    return variation_pool.pool_stats(load_variation_pool())


def grow_variations(config: dict, api_key: str, concept_ids: list[str],
                    provider_id: str | None = None,
                    log: Callable[[str], None] = lambda _m: None) -> dict:
    """Ask a text model for more subjects and treatments per concept.

    Growth is additive and permanent: new combinations get fresh variation
    numbers and are written to the pool file, so the ceiling on how many
    different images a concept can produce keeps rising. This spends text
    tokens only - no image is generated and no image credit is used.
    """
    client = make_client(config, api_key, provider_id)
    model = ai_variations.pick_text_model(client, config)
    log("Growing variations with text model: " + str(model))
    return ai_variations.grow(client, config, concept_ids, POOL_PATH, log)
KNOWN_ELIGIBLE_MODELS = [
    "nano-banana-pro",
    "nano-banana-2",
    "gpt-image-2",
    "gpt-image-2-5-flare",
    "gpt-image-2-5-sunburst",
    "venice-sd35",
    "chroma",
    "z-image-turbo",
    "wai-Illustrious",
]

SETTINGS_PATH = APP_DIR / "settings.json"


def load_settings() -> dict:
    """App-local preferences (currently just the selected provider)."""
    if not SETTINGS_PATH.exists():
        return {}
    try:
        with SETTINGS_PATH.open("r", encoding="utf-8") as handle:
            value = json.load(handle)
        return value if isinstance(value, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def save_settings(settings: dict) -> None:
    with SETTINGS_PATH.open("w", encoding="utf-8") as handle:
        json.dump(settings, handle, indent=2, ensure_ascii=False)


def provider_ids(config: dict) -> list[str]:
    return list((config.get("providers") or {}).keys())


def provider_label(config: dict, provider_id: str | None = None) -> str:
    """Human-facing provider name, e.g. "Venice" or "Mordiem"."""
    pid = provider_id or active_provider(config)
    settings = (config.get("providers") or {}).get(pid) or {}
    return settings.get("label") or pid.title()


def active_provider(config: dict) -> str:
    """Selected provider: saved preference, else config default, else the first."""
    available = provider_ids(config)
    chosen = load_settings().get("provider") or config.get("provider")
    if chosen in available:
        return chosen
    return available[0] if available else "venice"


def set_active_provider(config: dict, provider_id: str) -> None:
    if provider_id not in provider_ids(config):
        raise ValueError(f"Unknown provider: {provider_id}")
    settings = load_settings()
    settings["provider"] = provider_id
    save_settings(settings)


def provider_settings(config: dict, provider_id: str | None = None) -> dict:
    pid = provider_id or active_provider(config)
    providers = config.get("providers") or {}
    if pid not in providers:
        raise ValueError(f"Unknown provider: {pid}")
    return providers[pid] or {}


def load_model_catalog(config: dict, provider_id: str | None = None):
    """Bundled constraints catalog, for providers that publish none."""
    relative = provider_settings(config, provider_id).get("model_catalog")
    if not relative:
        return None
    path = APP_DIR / relative
    if not path.exists():
        return None
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, json.JSONDecodeError):
        return None


def default_output_dir() -> Path:
    return Path.home() / "Downloads" / "Adobe Stock Contributor"


BATCHES_FOLDER = "batches"
MAIN_BATCH = "(main folder)"


def batches_root(base_dir: Path) -> Path:
    return base_dir / BATCHES_FOLDER


def count_assets(batch_dir: Path) -> int:
    """How many JPEG files a batch currently holds."""
    assets = batch_dir / "upload_assets"
    if not assets.is_dir():
        return 0
    return sum(1 for entry in assets.iterdir() if entry.is_file())


def default_batch_name(model_id: str) -> str:
    """A sortable, unique batch name: date, time, then the model that made it."""
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    slug = re.sub(r"[^A-Za-z0-9]+", "-", model_id or "").strip("-").lower()[:24]
    return f"{stamp}_{slug}" if slug else stamp


def create_batch(base_dir: Path, model_id: str) -> Path:
    """Make a new batch folder so each run's images travel together."""
    root = batches_root(base_dir)
    name = default_batch_name(model_id)
    target = root / name
    suffix = 2
    while target.exists():
        target = root / f"{name}-{suffix}"
        suffix += 1
    (target / "upload_assets").mkdir(parents=True, exist_ok=True)
    (target / "raw").mkdir(parents=True, exist_ok=True)
    return target


def _batch_stamp(path: Path) -> float:
    """Sort batches by their manifest, or by their newest image, not folder mtime."""
    manifest_file = manifest_path(path)
    if manifest_file.exists():
        return manifest_file.stat().st_mtime
    assets = path / "upload_assets"
    stamps = [entry.stat().st_mtime for entry in assets.iterdir()] if assets.is_dir() else []
    return max(stamps) if stamps else 0.0


def _batch_row(name: str, path: Path) -> dict:
    return {
        "name": name,
        "path": path,
        "assets": count_assets(path),
        "rows": len(load_manifest(path).get("rows", [])),
        "modified": _batch_stamp(path),
    }


def _holds_generated_work(path: Path) -> bool:
    if manifest_path(path).exists():
        return True
    return count_assets(path) > 0


def list_batches(base_dir: Path) -> list[dict]:
    """Every batch folder under the base directory, newest first.

    The base directory itself is listed as the main batch when it already holds
    generated work, so images created before batch folders existed stay usable.
    """
    rows: list[dict] = []
    root = batches_root(base_dir)
    if root.is_dir():
        for entry in sorted(root.iterdir()):
            if entry.is_dir():
                rows.append(_batch_row(entry.name, entry))
    if _holds_generated_work(base_dir):
        rows.append(_batch_row(MAIN_BATCH, base_dir))
    # Real batch folders come first, newest first; the legacy main folder is kept
    # last so it can never become an accidental default.
    rows.sort(
        key=lambda row: (row["name"] != MAIN_BATCH, row["modified"], row["name"]),
        reverse=True,
    )
    return rows


def resolve_batch(base_dir: Path, name: str | None) -> Path | None:
    """Turn a selected batch name back into its folder, or None if unknown."""
    if not name:
        return None
    if name == MAIN_BATCH or name == str(base_dir):
        return base_dir
    candidate = batches_root(base_dir) / name
    return candidate if candidate.is_dir() else None


def ensure_batch(base_dir: Path, name: str | None, model_id: str) -> Path:
    """Resume the selected batch, or start a new one when none is selected."""
    existing = resolve_batch(base_dir, name)
    return existing if existing is not None else create_batch(base_dir, model_id)


def batch_label(base_dir: Path, path: Path) -> str:
    return MAIN_BATCH if path == base_dir else path.name


def load_config() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8-sig") as handle:
        config = yaml.safe_load(handle)
    config["_root"] = str(APP_DIR)
    return config


def load_overrides() -> dict:
    if not OVERRIDES_PATH.exists():
        return {}
    try:
        with OVERRIDES_PATH.open("r", encoding="utf-8") as handle:
            value = json.load(handle)
        return value if isinstance(value, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def save_overrides(overrides: dict) -> None:
    with OVERRIDES_PATH.open("w", encoding="utf-8") as handle:
        json.dump(overrides, handle, indent=2, ensure_ascii=False)


def concept_ids() -> list[str]:
    return concept_bank.list_concept_ids()


def get_concept(concept_id: str, overrides: dict | None = None) -> dict:
    concept = deepcopy(concept_bank.get_concept(concept_id))
    custom = (overrides or {}).get(concept_id, {})
    for field in ("niche", "title", "category", "content_type", "aspect", "keywords", "prompts", "titles"):
        if field in custom:
            concept[field] = deepcopy(custom[field])
    if not concept.get("titles"):
        concept["titles"] = list(concept_bank.VARIANT_TITLES.get(concept_id, []))
    return concept


def validate_concept(concept: dict, config: dict) -> None:
    if not str(concept.get("title", "")).strip():
        raise ValueError("Title cannot be empty.")
    if int(concept.get("category", 0)) not in concept_bank.CATEGORIES:
        raise ValueError("Adobe category must be between 1 and 21.")
    if concept.get("content_type") not in {"photo", "illustration"}:
        raise ValueError("Content type must be photo or illustration.")
    prompts = [str(item).strip() for item in concept.get("prompts", []) if str(item).strip()]
    if not prompts:
        raise ValueError("At least one prompt is required.")
    keywords = [str(item).strip() for item in concept.get("keywords", []) if str(item).strip()]
    if len(keywords) < int(config["compliance"].get("keyword_min", 5)):
        raise ValueError("At least five keywords are required.")
    guards = config.get("metadata_guards") or {}
    blocked = metadata.find_blocked(" ".join([concept["title"], *prompts, *keywords]), guards)
    if blocked:
        raise ValueError("Blocked brand, person, artist, or phrase: " + ", ".join(blocked))


def normalize_override(values: dict, config: dict) -> dict:
    prompts = values.get("prompts", [])
    if isinstance(prompts, str):
        prompts = [line.strip() for line in prompts.splitlines() if line.strip()]
    keywords = values.get("keywords", [])
    if isinstance(keywords, str):
        keywords = [item.strip() for item in keywords.split(",") if item.strip()]
    result = {
        "niche": str(values.get("niche", "")).strip(),
        "title": str(values.get("title", "")).strip(),
        "category": int(values.get("category", 0)),
        "content_type": str(values.get("content_type", "")).strip(),
        "aspect": str(values.get("aspect", "")).strip(),
        "keywords": keywords,
        "prompts": prompts,
    }
    validate_concept(result, config)
    return result


# App-facing aliases so callers reach concept variation helpers via workflow.
concept_variations = variations.concept_variations
variation_title = variations.variation_title
variation_prompt = variations.variation_prompt
variation_index_from_filename = variations.variation_index_from_filename


def portfolio_usage(base_dir: Path) -> dict:
    """Variations and titles already used across every batch in the base folder.

    Adobe compares a new image with the contributor's existing portfolio, so
    uniqueness is judged across all batches, not inside a single folder.
    """
    manifests = [load_manifest(batch["path"]) for batch in list_batches(base_dir)]
    if not manifests:
        manifests.append(load_manifest(base_dir))
    return variations.usage_from_manifests(manifests)


def plan_items(config: dict, selected_ids: list[str], overrides: dict, per_concept: int,
               used: dict | None = None,
               used_titles: set | None = None,
               pool: dict | None = None) -> list[dict]:
    """Plan the images a run would create, one fresh variation per image.

    ``used`` maps a concept id to the variation numbers already present in the
    portfolio and ``used_titles`` holds titles already used elsewhere, so
    re-running a concept yields different images and different titles instead
    of repeating the previous batch.
    """
    compliance = config["compliance"]
    # Distinct variations are not Adobe's "similar variants": each one pairs a
    # different subject with a different treatment. This ceiling only limits how
    # many images a single run may queue, so it is deliberately generous and
    # configurable rather than a three-image anti-spam clamp.
    maximum = int(compliance.get("max_variants_per_run", 500))
    per_concept = max(1, min(int(per_concept), maximum))
    title_max = int(compliance.get("title_max_chars", 70))
    used_map = used or {}
    taken_titles = {str(t).strip().lower() for t in (used_titles or set()) if str(t).strip()}
    items: list[dict] = []
    for concept_id in selected_ids:
        concept = get_concept(concept_id, overrides)
        validate_concept(concept, config)
        pool_entry = None
        if pool is not None:
            # Register the concept on demand, so a variation index chosen for a
            # genuinely new combination is stored rather than re-invented later.
            pool_entry = variation_pool.concept_entry(pool, concept_id)
        options = variations.concept_variations(concept_id, pool_entry)
        chosen, warnings = variations.choose_variations(
            concept, options, per_concept,
            used_map.get(concept_id) or set(), taken_titles, title_max,
        )
        for option in chosen:
            if "prompt" in option:
                prompt = option["prompt"]
                title = option.get("title")
            else:
                prompt = variations.variation_prompt(concept, option)
                title = variations.variation_title(concept, option, title_max)
            item_metadata = metadata.build_metadata(
                concept,
                option["index"],
                config.get("metadata_guards") or {},
                title_max_chars=title_max,
                keyword_max=int(compliance.get("keyword_max", 49)),
                filename_max_chars=int(compliance.get("filename_max_chars", 30)),
                title_override=title,
            )
            if warnings:
                item_metadata.setdefault("warnings", []).extend(warnings)
            if option.get("reused"):
                item_metadata.setdefault("warnings", []).append(
                    "variation " + str(option["index"]) + " was already used in this portfolio"
                )
            items.append({
                "concept": concept,
                "index": option["index"],
                "variation": option["index"],
                "prompt": prompt,
                "meta": item_metadata,
            })
    return items


def make_client(config: dict, api_key: str, provider_id: str | None = None) -> VeniceImageClient:
    """Build a client for the selected provider.

    Venice exposes live constraints; Mordiem forwards the same API but lists no
    constraints, so its bundled catalog keeps the Adobe 4 MP policy identical.
    """
    settings = provider_settings(config, provider_id)
    request = config.get("request") or {}
    return VeniceImageClient(
        api_key=api_key.strip() or None,
        base_url=settings.get("base_url"),
        timeout=int(request.get("timeout_seconds", 180)),
        max_retries=int(request.get("max_retries", 4)),
        key_envs=tuple(settings.get("api_key_env") or ()),
        policy=config.get("resolution_policy"),
        model_catalog=load_model_catalog(config, provider_id),
        label=settings.get("label") or (provider_id or active_provider(config)),
    )


def eligible_models(config: dict, api_key: str, provider_id: str | None = None) -> list[dict]:
    client = make_client(config, api_key, provider_id)
    rows = [row for row in client.describe_models() if row["adobe_eligible"]]
    return sorted(rows, key=lambda row: row.get("id") or "")


def build_negative_prompt(config: dict, concept: dict) -> str:
    negatives = config.get("negative_prompts") or {}
    parts = [negatives.get("universal", "")]
    if "no people" in " ".join(concept.get("prompts") or []).lower():
        parts.append(negatives.get("no_people", ""))
    return ", ".join(part.strip() for part in parts if part).strip().strip(",")


def manifest_path(output_dir: Path) -> Path:
    return output_dir / "manifest.json"


def load_manifest(output_dir: Path) -> dict:
    path = manifest_path(output_dir)
    if not path.exists():
        return {"rows": []}
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def save_manifest(output_dir: Path, manifest: dict) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    with manifest_path(output_dir).open("w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2, ensure_ascii=False)


def generate_batch(
    config: dict,
    api_key: str,
    model_id: str,
    selected_ids: list[str],
    overrides: dict,
    per_concept: int,
    output_dir: Path,
    log: Callable[[str], None],
    stop_event: threading.Event | None = None,
    provider_id: str | None = None,
    base_dir: Path | None = None,
) -> dict:
    client = make_client(config, api_key, provider_id)
    verdict = client.model_eligibility(model_id)
    if not verdict["eligible"]:
        raise IneligibleModelError(0, verdict["reason"])
    portfolio_root = Path(base_dir) if base_dir else output_dir
    usage = portfolio_usage(portfolio_root)
    pool = load_variation_pool()
    items = plan_items(config, selected_ids, overrides, per_concept,
                       used=usage["by_concept"], used_titles=usage["titles"],
                       pool=pool)
    # Planning may register a new combination with a fresh variation number;
    # saving keeps that number stable for every later run and batch.
    save_variation_pool(pool)
    output_dir.mkdir(parents=True, exist_ok=True)
    raw_dir = output_dir / "raw"
    assets_dir = output_dir / "upload_assets"
    raw_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)
    manifest = load_manifest(output_dir)
    rows = manifest.setdefault("rows", [])
    completed = {row.get("filename") for row in rows}
    generated = failed = skipped = 0
    stopped_reason = None
    request = config.get("request") or {}
    compliance = config["compliance"]
    # Output container for the raw reference image. PNG is the default.
    # A provider that caps its HTTP response (the Agent Zero gateway answers
    # 502 "Upstream response body too large" for a 4K PNG) declares jpeg or
    # webp instead. The Adobe upload is re-encoded to JPEG by
    # imaging.prepare_jpeg either way, so only the raw file changes.
    image_format = (provider_settings(config, provider_id).get("image_format")
                    or "png").lower()
    interval = float(request.get("request_interval_seconds", 4.0))
    for item in items:
        if stop_event and stop_event.is_set():
            log("Generation stopped by user.")
            break
        meta = item["meta"]
        if meta["filename"] in completed:
            skipped += 1
            log(f"Skip existing: {meta['filename']}")
            continue
        concept = item["concept"]
        raw_path = raw_dir / meta["filename"].replace(".jpg", "." + image_format)
        jpg_path = assets_dir / meta["filename"]
        log(f"Generating {meta['filename']} with {model_id}...")
        try:
            client.generate_to_file(
                model_id,
                item["prompt"],
                str(raw_path),
                aspect_ratio=concept.get("aspect"),
                steps=request.get("steps"),
                negative_prompt=build_negative_prompt(config, concept),
                fmt=image_format,
                hide_watermark=bool(request.get("hide_watermark", True)),
            )
            info = imaging.prepare_jpeg(
                str(raw_path),
                str(jpg_path),
                min_mp=float(compliance["min_megapixels"]),
                max_mp=float(compliance["max_megapixels"]),
                max_ai_mp=float(compliance["max_ai_target_megapixels"]),
                quality=int(compliance["jpeg_quality"]),
                max_mb=float(compliance["max_file_megabytes"]),
                subsampling_444=bool(compliance.get("jpeg_subsampling_444", True)),
                allow_upscale=bool(compliance.get("allow_ai_upscale", False)),
            )
            check = imaging.verify_jpeg(
                str(jpg_path),
                float(compliance["min_megapixels"]),
                float(compliance["max_megapixels"]),
                float(compliance["max_file_megabytes"]),
            )
            row = {
                "filename": meta["filename"],
                "title": meta["title"],
                "keywords": meta["keywords"],
                "category": meta["category"],
                "releases": "",
                "concept": concept["id"],
                "variation": item["index"],
                "niche": concept["niche"],
                "content_type": concept["content_type"],
                "model": model_id,
                "provider": client.label,
                "sizing": verdict["sizing"],
                "request_resolution": verdict.get("resolution"),
                "ai_generated": True,
                "output": str(jpg_path),
                "width": info["width"],
                "height": info["height"],
                "megapixels": info["megapixels"],
                "bytes": info["bytes"],
                "compliance_ok": check["ok"],
            }
            rows.append(row)
            save_manifest(output_dir, manifest)
            generated += 1
            log(f"Saved {jpg_path.name}: {info['width']}x{info['height']}, {info['megapixels']} MP")
        except CreditExhaustedError as exc:
            # Out of credit: stop the whole batch instead of retrying every
            # remaining image, and keep everything already generated.
            failed += 1
            stopped_reason = "credits"
            log(f"STOPPED {meta['filename']}: the provider has no credit left.")
            log(f"  {exc}")
            log(f"Keeping the {generated} image(s) already generated in this batch; "
                "no further requests will be sent.")
            break
        except Exception as exc:  # continue the batch while reporting each failure
            failed += 1
            log(f"FAILED {meta['filename']}: {exc}")
        if interval and not (stop_event and stop_event.is_set()):
            time.sleep(interval)
    remaining = max(0, len(items) - generated - failed - skipped)
    return {
        "generated": generated,
        "failed": failed,
        "skipped": skipped,
        "remaining": remaining,
        "stopped_reason": stopped_reason,
        "rows": len(rows),
        "output": str(output_dir),
    }


def validate_csv_for_upload(config: dict, output_dir: Path) -> dict:
    """Check an exported CSV against Adobe's documented CSV requirements.

    Adobe matches each CSV row to an uploaded file by exact filename, including
    case and extension. A CSV whose filenames do not match the assets is
    accepted by the portal but indexes nothing, which looks like a failed
    upload. This reports every mismatch before the user uploads.
    """
    import csv as _csv

    problems: list[str] = []
    notes: list[str] = []
    csv_path = output_dir / "adobe_stock_upload.csv"
    if not csv_path.exists():
        return {"ok": False, "problems": [f"No CSV found at {csv_path}"],
                "notes": [], "rows": 0, "csv": str(csv_path)}

    raw = csv_path.read_bytes()
    if raw[:3] == b"\xef\xbb\xbf":
        problems.append("CSV starts with a UTF-8 byte order mark; Adobe expects plain UTF-8")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return {"ok": False, "problems": [f"CSV is not valid UTF-8: {exc}"],
                "notes": [], "rows": 0, "csv": str(csv_path)}

    rows = [row for row in _csv.reader(io.StringIO(text)) if any(cell.strip() for cell in row)]
    if not rows:
        return {"ok": False, "problems": ["CSV has no data rows"],
                "notes": [], "rows": 0, "csv": str(csv_path)}

    expected = list(csv_builder.HEADER)
    if rows[0] != expected:
        problems.append(
            "Header must be exactly " + ",".join(expected)
            + "; found " + ",".join(rows[0])
        )

    compliance = config["compliance"]
    title_max = int(compliance.get("title_max_chars", 70))
    keyword_max = int(compliance.get("keyword_max", 49))
    keyword_min = int(compliance.get("keyword_min", 5))
    filename_max = int(compliance.get("filename_max_chars", 30))

    assets_dir = output_dir / "upload_assets"
    assets = {p.name for p in assets_dir.glob("*")} if assets_dir.exists() else set()
    assets_lower = {name.lower(): name for name in assets}

    data_rows = rows[1:]
    seen: set[str] = set()
    for number, row in enumerate(data_rows, start=2):
        if len(row) != len(expected):
            problems.append(f"Row {number}: expected {len(expected)} columns, found {len(row)}")
            continue
        filename, title, keywords, category, _releases = row

        if not filename:
            problems.append(f"Row {number}: filename is empty")
        else:
            if len(filename) > filename_max:
                problems.append(
                    f"Row {number}: filename '{filename}' is {len(filename)} characters, "
                    f"over the {filename_max} limit"
                )
            if filename not in assets:
                actual = assets_lower.get(filename.lower())
                if actual:
                    problems.append(
                        f"Row {number}: filename case mismatch '{filename}' vs '{actual}' "
                        "(Adobe matches exactly)"
                    )
                else:
                    problems.append(
                        f"Row {number}: no file named '{filename}' in upload_assets"
                    )
            if filename in seen:
                problems.append(f"Row {number}: duplicate filename '{filename}'")
            seen.add(filename)

        if not title.strip():
            problems.append(f"Row {number}: title is empty")
        elif len(title) > title_max:
            problems.append(
                f"Row {number}: title is {len(title)} characters, over the {title_max} limit"
            )

        keyword_list = [part for part in keywords.split(",") if part.strip()]
        if len(keyword_list) < keyword_min:
            problems.append(
                f"Row {number}: {len(keyword_list)} keywords, Adobe needs at least {keyword_min}"
            )
        elif len(keyword_list) > keyword_max:
            problems.append(
                f"Row {number}: {len(keyword_list)} keywords, over the {keyword_max} limit"
            )

        try:
            category_number = int(category)
        except (TypeError, ValueError):
            problems.append(f"Row {number}: category '{category}' is not a number")
        else:
            if category_number not in concept_bank.CATEGORIES:
                problems.append(
                    f"Row {number}: category {category_number} is outside Adobe's 1-21 range"
                )

    title_counts: dict[str, int] = {}
    for row in data_rows:
        if len(row) == len(expected):
            key = row[1].strip().lower()
            title_counts[key] = title_counts.get(key, 0) + 1
    repeated = sorted(name for name, count in title_counts.items() if count > 1 and name)
    if repeated:
        notes.append(
            f"{len(repeated)} title(s) appear on more than one image in this "
            "CSV: " + "; ".join(repeated[:3])
        )

    unlisted = sorted(assets - seen)
    if unlisted:
        notes.append(
            f"{len(unlisted)} file(s) in upload_assets have no CSV row and would upload "
            "without metadata: " + ", ".join(unlisted[:5])
        )

    return {
        "ok": not problems,
        "problems": problems,
        "notes": notes,
        "rows": len(data_rows),
        "csv": str(csv_path),
    }


def refresh_manifest_titles(config: dict, output_dir: Path,
                           overrides: dict | None = None,
                           pool: dict | None = None) -> dict:
    """Re-apply the current concept titles to already-generated manifest rows.

    Assets generated before per-variant titles existed still carry the old
    generic concept title, which describes the subject but not the specific
    image. Regenerating them would spend credits for no visual change, so the
    stored metadata is corrected instead.

    The variation pool is consulted, so an AI-grown variation resolves to its
    own title. When a filename's variation number matches nothing, the stored
    title is kept and reported: inventing a fallback title would describe an
    image that does not exist.
    """
    if pool is None:
        pool = load_variation_pool()
    manifest = load_manifest(output_dir)
    rows = manifest.get("rows", [])
    updated: list[dict] = []
    unresolved: list[str] = []
    for row in rows:
        concept_id = row.get("concept")
        if not concept_id:
            continue
        try:
            concept = get_concept(concept_id, overrides)
        except KeyError:
            continue
        if not (concept.get("titles") or []):
            continue
        # One or more digits, so a concept with a hundred variations is read
        # correctly instead of being truncated to its last two digits.
        match = re.search(r"_(\d+)\.[A-Za-z0-9]+$", str(row.get("filename", "")))
        index = int(match.group(1)) if match else 1
        pool_entry = variation_pool.concept_entry(pool, concept_id)
        variation = next(
            (v for v in concept_variations(concept_id, pool_entry)
             if v["index"] == index), None
        )
        if variation is None:
            unresolved.append(f"{row.get('filename')} (variation {index})")
            continue
        new_title = variation_title(
            concept, variation, int(config["compliance"].get("title_max_chars", 70))
        )
        if new_title and new_title != row.get("title"):
            updated.append({"filename": row.get("filename"),
                            "before": row.get("title"), "after": new_title})
            row["title"] = new_title
    if updated:
        save_manifest(output_dir, manifest)
    return {"updated": updated, "rows": len(rows), "unresolved": unresolved}


def export_csv(config: dict, output_dir: Path,
               overrides: dict | None = None) -> dict:
    manifest = load_manifest(output_dir)
    if not manifest.get("rows"):
        raise ValueError("No generated images are in the manifest yet.")
    refresh = refresh_manifest_titles(config, output_dir, overrides)
    rows = load_manifest(output_dir).get("rows", [])
    csv_path = output_dir / "adobe_stock_upload.csv"
    compliance = config["compliance"]
    result = csv_builder.write_csv(
        rows,
        str(csv_path),
        max_rows=int(compliance["csv_max_rows"]),
        max_bytes=int(compliance["csv_max_bytes"]),
    )
    result["titles_refreshed"] = refresh["updated"]
    return result


def verify_assets(config: dict, output_dir: Path) -> list[dict]:
    manifest = load_manifest(output_dir)
    compliance = config["compliance"]
    results = []
    for row in manifest.get("rows", []):
        path = Path(row["output"])
        if not path.exists():
            results.append({"filename": row["filename"], "ok": False, "problems": ["missing file"]})
            continue
        check = imaging.verify_jpeg(
            str(path),
            float(compliance["min_megapixels"]),
            float(compliance["max_megapixels"]),
            float(compliance["max_file_megabytes"]),
        )
        check["filename"] = row["filename"]
        results.append(check)
    return results


def save_plan(plan: list[dict], output_dir: Path, model_id: str,
              provider_id: str | None = None) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "dry_run_plan.json"
    payload = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "provider": provider_id or active_provider({}),
        "model": model_id,
        "images_created": False,
        "items": [
            {
                "filename": item["meta"]["filename"],
                "title": item["meta"]["title"],
                "keywords": item["meta"]["keywords"],
                "category": item["meta"]["category"],
                "concept": item["concept"]["id"],
                "prompt": item["prompt"],
            }
            for item in plan
        ],
    }
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False)
    return path
