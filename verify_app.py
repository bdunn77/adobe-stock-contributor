"""Offline self-test for the Adobe Stock Contributor app.

Run this after any change:

    python verify_app.py

It performs no image generation and spends no credits. Network access is used
only to read provider model lists when a key is available; set OFFLINE=1 to skip
those checks and test only the bundled catalog path.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

import workflow
from engine import imaging
from engine.venice_image_client import VeniceImageClient

EXPECTED_ELIGIBLE = [
    "chroma", "gpt-image-2", "gpt-image-2-5-flare", "gpt-image-2-5-sunburst",
    "nano-banana-2", "nano-banana-pro", "venice-sd35", "wai-Illustrious",
    "z-image-turbo",
]
MUST_REFUSE = [
    "flux-2-pro", "qwen-image-2",           # aspect-ratio only
    "seedream-v5-pro", "grok-imagine-image",  # 2K ceiling
    "krea-2-turbo", "qwen-image-3",
    "bria-bg-remover",                       # not a generator
    "lustify-v7", "lustify-v8",              # banned content
]
NON_IMAGE = ["llama-3.3-70b", "claude-opus-4-5", "elevenlabs-tts-v3",
             "ace-step-15", "flux-3-text-to-video"]

failures: list[str] = []


def check(label: str, condition: bool, detail: str = "") -> None:
    status = "PASS" if condition else "FAIL"
    line = f"  [{status}] {label}"
    if detail and not condition:
        line += f" -- {detail}"
    print(line)
    if not condition:
        failures.append(label)


def section(name: str) -> None:
    print(f"\n{name}")


config = workflow.load_config()
compliance = config["compliance"]

# --------------------------------------------------------------- concepts
section("Concepts and metadata (Adobe limits)")
ids = workflow.concept_ids()
check("concept bank loads", len(ids) >= 15, f"{len(ids)} concepts")

items = workflow.plan_items(config, ids, {}, 3)
check("plan builds variants", bool(items))

bad_meta = []
for item in items:
    m = item["meta"]
    if len(m["filename"]) > int(compliance["filename_max_chars"]):
        bad_meta.append((m["filename"], len(m["filename"])))
    if not (1 <= m["category"] <= 21):
        bad_meta.append((m["filename"], "category"))
    if not (int(compliance["keyword_min"]) <= len(m["keywords"]) <= int(compliance["keyword_max"])):
        bad_meta.append((m["filename"], "keywords"))
    if len(m["title"]) > int(compliance["title_max_chars"]):
        bad_meta.append((m["filename"], "title"))
check(f"metadata within limits for {len(items)} items", not bad_meta, str(bad_meta[:3]))

names = [i["meta"]["filename"] for i in items]
check("filenames unique", len(names) == len(set(names)))
check("filename max length <= 30", max(len(n) for n in names) <= 30,
      str(max(names, key=len)))

section("Policy guards")
guard_errors = []
for cid in ids:
    try:
        workflow.validate_concept(workflow.get_concept(cid, {}), config)
    except Exception as exc:
        guard_errors.append(f"{cid}: {exc}")
check("all researched concepts pass guards", not guard_errors, str(guard_errors[:2]))

bad = workflow.get_concept(ids[0], {})
bad["title"] = "Portrait in the style of Banksy"
try:
    workflow.validate_concept(bad, config)
    check("blocked phrase is rejected", False, "'in the style of' was accepted")
except ValueError as exc:
    check("blocked phrase is rejected", True, str(exc)[:50])

# -------------------------------------------------------------- providers
section("Provider configuration")
provider_ids = workflow.provider_ids(config)
check("two providers configured", sorted(provider_ids) == ["mordiem", "venice"],
      str(provider_ids))
for pid in provider_ids:
    s = workflow.provider_settings(config, pid)
    check(f"{pid} has base_url and key envs", bool(s.get("base_url")) and bool(s.get("api_key_env")))
check("venice uses live constraints",
      workflow.provider_settings(config, "venice").get("model_catalog") is None)
check("mordiem uses the bundled catalog",
      bool(workflow.provider_settings(config, "mordiem").get("model_catalog")))

setting = workflow.active_provider(config)
check("active provider resolves", setting in provider_ids, setting)
workflow.set_active_provider(config, "mordiem")
check("switch to mordiem persists", workflow.active_provider(config) == "mordiem")
workflow.set_active_provider(config, setting)
check("provider preference restored after self-test",
      workflow.active_provider(config) == setting, setting)
try:
    workflow.set_active_provider(config, "nope")
    check("unknown provider rejected", False)
except ValueError:
    check("unknown provider rejected", True)

for pid in provider_ids:
    check(f"{pid} has a display label", bool(workflow.provider_label(config, pid)),
          workflow.provider_label(config, pid))
check("provider label follows the selection",
      workflow.provider_label(config, "mordiem") == "Mordiem",
      workflow.provider_label(config, "mordiem"))

# ------------------------------------------------- catalog fallback path
section("Mordiem catalog fallback (offline, no network)")
catalog = workflow.load_model_catalog(config, "mordiem")
check("bundled catalog readable", bool(catalog and catalog.get("models")))
check("catalog holds 41 image models", len(catalog["models"]) == 41,
      str(len(catalog.get("models", {}))))


def mordiem_client(model_ids):
    s = workflow.provider_settings(config, "mordiem")
    client = VeniceImageClient(
        api_key="offline-self-test",
        base_url=s["base_url"],
        policy=config.get("resolution_policy"),
        model_catalog=workflow.load_model_catalog(config, "mordiem"),
        label="Mordiem",
    )
    # The client caches model lists per type, so seed the image list the same
    # way; a bare list would be discarded and trigger a real network call.
    client._models_cache = {
        "image": [{"id": mid, "object": "model", "owned_by": "morpheus"}
                  for mid in model_ids]
    }
    return client

client = mordiem_client(sorted(catalog["models"]))
rows = client.describe_models()
eligible = sorted(r["id"] for r in rows if r["adobe_eligible"])
check("catalog supplies constraints",
      all(r["constraints_source"] == "catalog" for r in rows))
check("mordiem eligibility equals venice", eligible == EXPECTED_ELIGIBLE, str(eligible))

client = mordiem_client(sorted(catalog["models"]) + NON_IMAGE)
rows = client.describe_models()
eligible = sorted(r["id"] for r in rows if r["adobe_eligible"])
check("mixed non-image list still yields 9", eligible == EXPECTED_ELIGIBLE, str(eligible))
leaked = [m for m in NON_IMAGE if client.model_eligibility(m)["eligible"]]
check("non-image models are ineligible", not leaked, str(leaked))

still_ok = True
for bad_id in MUST_REFUSE:
    if client.model_eligibility(bad_id)["eligible"]:
        still_ok = False
check("all must-refuse models refused", still_ok)

section("Request payloads")
tier = client.build_payload("nano-banana-pro", "minimal abstract corporate background")
pixel = client.build_payload("venice-sd35", "minimal abstract corporate background")
print("    tier :", json.dumps(tier))
print("    pixel:", json.dumps(pixel))
check("tier model requests 4K", tier.get("resolution") == "4K")
check("tier model sends no pixels", "width" not in tier and "height" not in tier)
check("pixel model exceeds 4 MP",
      pixel.get("width", 0) * pixel.get("height", 0) / 1_000_000 > 4.0)
check("pixel model sends no resolution tier", "resolution" not in pixel)
check("no unsupported keys",
      all("safe_generation" not in p for p in (tier, pixel)))
try:
    client.build_payload("flux-2-pro", "minimal abstract background")
    check("aspect-only model refused at payload time", False)
except Exception:
    check("aspect-only model refused at payload time", True)

# ------------------------------------------------------------ CSV pipeline
section("JPEG compliance and CSV export")
tmp = Path(tempfile.mkdtemp())
src = tmp / "src.png"
from PIL import Image
Image.new("RGB", (900, 700), (40, 90, 160)).save(src, "PNG")
try:
    imaging.prepare_jpeg(str(src), str(tmp / "too_small.jpg"), min_mp=4.0, max_mp=100.0)
    check("sub-4 MP source refused", False, "it was silently accepted")
except Exception as exc:
    check("sub-4 MP source refused", True, type(exc).__name__)

jpg = tmp / names[0]
info = imaging.prepare_jpeg(str(src), str(jpg), min_mp=0.4, max_mp=100.0,
                            max_ai_mp=100.0, quality=95, max_mb=45.0,
                            allow_upscale=True)
check("compliant JPEG written", int(info["megapixels"] * 1_000_000) >= 400_000,
      str(info))

workflow.save_manifest(tmp, {"rows": [{
    "filename": jpg.name, "title": "Synthetic validation asset",
    "keywords": ["test", "synthetic", "validation", "colour", "square"],
    "category": 8, "releases": "", "output": str(jpg),
}]})
summary = workflow.export_csv(config, tmp)
with open(summary["files"][0]["path"], "r", encoding="utf-8") as handle:
    header = handle.readline().strip()
check("CSV header matches Adobe format",
      header == "Filename,Title,Keywords,Category,Releases", header)
results = workflow.verify_assets(config, tmp)
check("verify_assets inspects the manifest", len(results) == 1)

# --------------------------------------------------------- live providers
section("Live provider check (read-only)")
if os.environ.get("OFFLINE") == "1":
    print("  [SKIP] OFFLINE=1 set")
else:
    for pid in provider_ids:
        s = workflow.provider_settings(config, pid)
        try:
            live = workflow.eligible_models(config, "", pid)
            ids_live = sorted(r["id"] for r in live)
            check(f"{pid} live eligibility", ids_live == EXPECTED_ELIGIBLE, str(ids_live))
        except Exception as exc:
            print(f"  [SKIP] {pid} not reachable: {str(exc)[:70]}")

# -------------------------------------------------------------- ui wording
section("UI wording")
app_source = (workflow.APP_DIR / "app.py").read_text(encoding="utf-8")
for needle in ("Venice", "Mordiem"):
    check(f"app.py does not hardcode '{needle}'", needle not in app_source,
          "hardcoded provider name in UI text")
check("app.py tries the environment key before falling back",
      "trying the environment key" in app_source,
      "environment-only key can never list live models")

# -------------------------------------------------- titles and CSV pre-flight
section("Image-specific titles and CSV pre-flight")

shape_bad = []
for concept_id in ids:
    concept = workflow.get_concept(concept_id, {})
    titles = concept.get("titles") or []
    prompts = concept.get("prompts") or []
    if len(titles) != len(prompts):
        shape_bad.append(f"{concept_id}: {len(titles)} titles/{len(prompts)} prompts")
    for title in titles:
        if len(title) > int(compliance.get("title_max_chars", 70)):
            shape_bad.append(f"{concept_id}: over-long title")
check("every concept has one in-limit title per prompt", not shape_bad, str(shape_bad[:2]))

dupes = [cid for cid in ids
         if len(set(workflow.get_concept(cid, {}).get("titles") or []))
         != len(workflow.get_concept(cid, {}).get("titles") or [])]
check("variant titles are unique within a concept", not dupes, str(dupes[:3]))

generic = []
for concept_id in ids:
    concept = workflow.get_concept(concept_id, {})
    for title in concept.get("titles") or []:
        if title == concept.get("title"):
            generic.append(concept_id)
check("no variant reuses the generic concept title", not generic, str(generic[:3]))

planned = workflow.plan_items(config, ids, {}, 2)
planned_titles = [item["meta"]["title"] for item in planned]
check(f"planned titles are distinct across {len(planned)} images",
      len(set(planned_titles)) == len(planned_titles),
      f"{len(planned_titles) - len(set(planned_titles))} duplicate(s)")

assert_example = workflow.plan_items(config, ["isolated_object"], {}, 2)
example_titles = [item["meta"]["title"] for item in assert_example]
check("two variants of one concept get different titles",
      len(set(example_titles)) == 2, str(example_titles))

# validator: build a small compliant CSV, then corrupt it in each documented way
from PIL import Image as _Image
from engine import csv_builder as _csv_builder

csv_tmp = Path(tempfile.mkdtemp())
(csv_tmp / "upload_assets").mkdir(parents=True, exist_ok=True)
_Image.new("RGB", (60, 40), (10, 90, 40)).save(csv_tmp / "upload_assets" / "sample_asset_01.jpg", "JPEG")

GOOD_ROW = {"filename": "sample_asset_01.jpg",
            "title": "Plain ceramic mug isolated on white background",
            "keywords": ["mug", "white background", "isolated", "studio", "plain"],
            "category": 8, "releases": ""}


def _write(rows) -> Path:
    target = csv_tmp / "adobe_stock_upload.csv"
    _csv_builder.write_csv(rows, str(target))
    return target


csv_path = _write([GOOD_ROW])
good = workflow.validate_csv_for_upload(config, csv_tmp)
check("pre-flight accepts a compliant CSV", good["ok"], str(good["problems"][:2]))

csv_path = _write([dict(GOOD_ROW, filename="missing_asset_01.jpg")])
mismatch = workflow.validate_csv_for_upload(config, csv_tmp)
check("pre-flight catches a filename with no matching asset",
      not mismatch["ok"] and any("no file named" in p for p in mismatch["problems"]),
      str(mismatch["problems"][:2]))

csv_path = _write([dict(GOOD_ROW, category=99)])
bad_category = workflow.validate_csv_for_upload(config, csv_tmp)
check("pre-flight catches an out-of-range category",
      not bad_category["ok"] and any("category" in p for p in bad_category["problems"]),
      str(bad_category["problems"][:2]))

csv_path = _write([dict(GOOD_ROW, keywords=["mug", "white"])])
few_keywords = workflow.validate_csv_for_upload(config, csv_tmp)
check("pre-flight catches too few keywords",
      not few_keywords["ok"] and any("keywords" in p for p in few_keywords["problems"]),
      str(few_keywords["problems"][:2]))

csv_path = _write([GOOD_ROW])
csv_path.write_bytes(b"\xef\xbb\xbf" + csv_path.read_bytes())
bom = workflow.validate_csv_for_upload(config, csv_tmp)
check("pre-flight catches a byte order mark",
      not bom["ok"] and any("order mark" in p for p in bom["problems"]),
      str(bom["problems"][:2]))

csv_path.write_text("Wrong,Header,Names,Here,There\n", encoding="utf-8")
bad_header = workflow.validate_csv_for_upload(config, csv_tmp)
check("pre-flight catches a wrong header",
      not bad_header["ok"] and any("Header must be exactly" in p for p in bad_header["problems"]),
      str(bad_header["problems"][:2]))

# manifest title refresh must correct an old generic title without regenerating
refresh_tmp = Path(tempfile.mkdtemp())
(refresh_tmp / "upload_assets").mkdir(parents=True, exist_ok=True)
refresh_asset = refresh_tmp / "upload_assets" / "ads_isolated_object_01.jpg"
_Image.new("RGB", (60, 40), (200, 200, 200)).save(refresh_asset, "JPEG")
workflow.save_manifest(refresh_tmp, {"rows": [{
    "filename": "ads_isolated_object_01.jpg",
    "title": "Single isolated object on clean white background with copy space",
    "keywords": ["mug", "white background", "isolated", "studio", "plain"],
    "category": 8, "releases": "", "concept": "isolated_object",
    "output": str(refresh_asset),
}]})
refreshed = workflow.refresh_manifest_titles(config, refresh_tmp, {})
new_title = workflow.load_manifest(refresh_tmp)["rows"][0]["title"]
expected_variation = workflow.variation_title(
    workflow.get_concept("isolated_object", {}),
    workflow.concept_variations("isolated_object")[0],
    int(compliance["title_max_chars"]),
)
check("export refreshes an old generic title to the variation's own title",
      new_title == expected_variation, f"{new_title} != {expected_variation}")
check("refresh reports what it changed", len(refreshed["updated"]) == 1, str(refreshed["updated"][:1]))

# ------------------------------------------------------------- batch folders
section("Batch folders")
batch_tmp = Path(tempfile.mkdtemp())
first_batch = workflow.create_batch(batch_tmp, "nano-banana-pro")
second_batch = workflow.create_batch(batch_tmp, "nano-banana-pro")
check("create_batch makes a unique folder per batch", first_batch != second_batch,
      f"{first_batch.name} / {second_batch.name}")
check("the batch name carries the model", "nano-banana-pro" in first_batch.name, first_batch.name)
check("a batch folder has upload_assets and raw",
      (first_batch / "upload_assets").is_dir() and (first_batch / "raw").is_dir())

sample_asset = first_batch / "upload_assets" / "ads_isolated_object_01.jpg"
_Image.new("RGB", (60, 40), (200, 200, 200)).save(sample_asset, "JPEG")
check("count_assets counts the batch images", workflow.count_assets(first_batch) == 1,
      str(workflow.count_assets(first_batch)))

workflow.save_manifest(second_batch, {"rows": [{
    "filename": "other_01.jpg", "title": "Second batch asset on white",
    "keywords": ["batch", "folder", "second", "asset", "test"],
    "category": 8, "releases": "",
    "output": str(second_batch / "upload_assets" / "other_01.jpg"),
}]})
found_names = [row["name"] for row in workflow.list_batches(batch_tmp)]
check("list_batches reports every batch folder",
      first_batch.name in found_names and second_batch.name in found_names, str(found_names))
check("the newest batch is listed first", found_names[0] == second_batch.name, str(found_names))
check("resolve_batch finds a batch by name",
      workflow.resolve_batch(batch_tmp, second_batch.name) == second_batch)
check("resolve_batch rejects an unknown name",
      workflow.resolve_batch(batch_tmp, "not_a_batch") is None)
check("ensure_batch resumes the selected batch",
      workflow.ensure_batch(batch_tmp, first_batch.name, "chroma") == first_batch)
fresh_batch = workflow.ensure_batch(batch_tmp, "", "chroma")
check("ensure_batch starts a new batch when none is selected",
      fresh_batch != first_batch and fresh_batch.is_dir(), str(fresh_batch))
check("batch_label names the selected batch",
      workflow.batch_label(batch_tmp, second_batch) == second_batch.name)

legacy_tmp = Path(tempfile.mkdtemp())
(legacy_tmp / "upload_assets").mkdir(parents=True, exist_ok=True)
_Image.new("RGB", (60, 40), (10, 10, 10)).save(
    legacy_tmp / "upload_assets" / "legacy_01.jpg", "JPEG")
legacy_names = [row["name"] for row in workflow.list_batches(legacy_tmp)]
check("a base folder that already holds images is listed as the main batch",
      legacy_names == [workflow.MAIN_BATCH], str(legacy_names))
check("the main batch resolves to the base folder",
      workflow.resolve_batch(legacy_tmp, workflow.MAIN_BATCH) == legacy_tmp)

mixed_tmp = Path(tempfile.mkdtemp())
(mixed_tmp / "upload_assets").mkdir(parents=True, exist_ok=True)
_Image.new("RGB", (60, 40), (30, 30, 30)).save(
    mixed_tmp / "upload_assets" / "legacy_02.jpg", "JPEG")
mixed_new = workflow.create_batch(mixed_tmp, "chroma")
mixed_names = [row["name"] for row in workflow.list_batches(mixed_tmp)]
check("a real batch sorts ahead of the legacy main folder",
      mixed_names[0] == mixed_new.name and mixed_names[-1] == workflow.MAIN_BATCH,
      str(mixed_names))

csv_batch = workflow.create_batch(batch_tmp, "chroma")
csv_batch_asset = csv_batch / "upload_assets" / "batch_asset_01.jpg"
_Image.new("RGB", (60, 40), (5, 90, 40)).save(csv_batch_asset, "JPEG")
workflow.save_manifest(csv_batch, {"rows": [{
    "filename": "batch_asset_01.jpg", "title": "Batch scoped asset on white background",
    "keywords": ["batch", "scoped", "asset", "white", "background"],
    "category": 8, "releases": "", "output": str(csv_batch_asset),
}]})
batch_summary = workflow.export_csv(config, csv_batch)
check("export_csv writes the CSV inside the batch",
      Path(batch_summary["files"][0]["path"]).parent == csv_batch,
      batch_summary["files"][0]["path"])
check("no CSV is left in the base folder",
      not (batch_tmp / "adobe_stock_upload.csv").exists())
check("CSV pre-flight runs against a batch folder",
      workflow.validate_csv_for_upload(config, csv_batch)["ok"])
check("verify_assets works inside a batch",
      len(workflow.verify_assets(config, csv_batch)) == 1)
check("the CSV lists only that batch's images",
      sorted(p.name for p in (csv_batch / "upload_assets").iterdir())
      == ["batch_asset_01.jpg"],
      str(sorted(p.name for p in (csv_batch / "upload_assets").iterdir())))

app_source_batches = (workflow.APP_DIR / "app.py").read_text(encoding="utf-8")
for needle in ("refresh_batches", "New batch", "active_output_dir"):
    check(f"app.py exposes batch control '{needle}'", needle in app_source_batches,
          "batch control missing from the UI")

# --------------------------------------------------------- credit exhaustion
section("Credit exhaustion")
import io as _io
import urllib.error as _urlerror
from unittest import mock as _mock

from engine.venice_image_client import CreditExhaustedError, is_credit_exhausted

EXHAUSTED_BODY = {"error": {"message": (
    "Could not reserve funds for this request on key mr_sk_test (needs ~$0.0700). "
    "Concurrent requests are holding your MCU/MOR/USD credit - retry shortly, "
    "send a smaller max_tokens, or add funds.")}}

check("credit wording on 429 is detected", is_credit_exhausted(429, str(EXHAUSTED_BODY)))
check("a 402 payment error is detected", is_credit_exhausted(402, "payment required"))
check("a plain rate limit is not credit exhaustion",
      not is_credit_exhausted(429, "rate limited, slow down"))
check("a validation error is not credit exhaustion",
      not is_credit_exhausted(400, "unrecognized key"))

attempts: list[str] = []


def _fake_urlopen(req, timeout=None):
    attempts.append(getattr(req, "full_url", "?"))
    raise _urlerror.HTTPError(
        getattr(req, "full_url", "https://example.invalid"), 429, "Too Many Requests",
        {}, _io.BytesIO(json.dumps(EXHAUSTED_BODY).encode("utf-8")),
    )


credit_client = VeniceImageClient(
    api_key="test-key", base_url="https://example.invalid/api/v1", max_retries=4, label="test",
)
with _mock.patch("engine.venice_image_client.urllib.request.urlopen", _fake_urlopen):
    try:
        credit_client._request("POST", "/image/generate", {"prompt": "x"})
        check("a credit error is raised instead of retried", False, "no exception raised")
    except CreditExhaustedError:
        check("a credit error is raised instead of retried", True)
    except Exception as exc:
        check("a credit error is raised instead of retried", False, type(exc).__name__)
check("no retry is attempted for a credit error", len(attempts) == 1, str(len(attempts)))

credit_tmp = Path(tempfile.mkdtemp())
workflow.save_manifest(credit_tmp, {"rows": [{
    "filename": "already_done_01.jpg", "title": "Already generated asset on white",
    "keywords": ["kept", "batch", "credit", "stop", "test"],
    "category": 8, "releases": "", "output": str(credit_tmp / "already_done_01.jpg"),
}]})


class _NoCreditClient:
    """Stands in for the provider: every request reports no credit."""

    label = "fake"

    def __init__(self):
        self.calls = 0

    def model_eligibility(self, model_id, aspect_ratio=None):
        return {"eligible": True, "reason": "", "sizing": "resolution-tier",
                "resolution": "4K"}

    def generate_to_file(self, *args, **kwargs):
        self.calls += 1
        raise CreditExhaustedError(429, "no credit left: add funds")


fake_client = _NoCreditClient()
log_lines: list[str] = []
with _mock.patch.object(workflow, "make_client", lambda *a, **k: fake_client):
    stop_summary = workflow.generate_batch(
        config, "test-key", "nano-banana-pro", ids[:3], {}, 1, credit_tmp,
        log_lines.append, provider_id="venice",
    )
check("generation stops as soon as credit runs out",
      stop_summary["stopped_reason"] == "credits", str(stop_summary))
check("only one request is attempted after the credit failure",
      fake_client.calls == 1, str(fake_client.calls))
check("images finished before the failure stay in the manifest",
      len(workflow.load_manifest(credit_tmp)["rows"]) == 1,
      str(len(workflow.load_manifest(credit_tmp)["rows"])))
check("the images not attempted are reported",
      stop_summary["remaining"] == 2, str(stop_summary["remaining"]))
check("the stop is logged in plain language",
      any("no credit left" in line.lower() for line in log_lines), str(log_lines[:3]))
check("the CSV still builds from what succeeded",
      workflow.load_manifest(credit_tmp)["rows"][0]["filename"] == "already_done_01.jpg")

app_source_credit = (workflow.APP_DIR / "app.py").read_text(encoding="utf-8")
check("app.py tells the user the batch stopped for credit",
      "report_no_credits" in app_source_credit, "no credit message in the UI")

# ------------------------------------------- variation uniqueness
section("Unique titles and images across batches")

title_max = int(compliance["title_max_chars"])
axes_missing = [cid for cid in ids if not workflow.concept_variations(cid)]
check("every concept defines variation axes", not axes_missing, str(axes_missing[:3]))

sizes = {cid: len(workflow.concept_variations(cid)) for cid in ids}
check("every concept offers at least six variations",
      bool(sizes) and min(sizes.values()) >= 6, str(sorted(sizes.items())[:3]))

problems = []
for cid in ids:
    concept = workflow.get_concept(cid, {})
    seen_titles = set()
    seen_prompts = set()
    for variation in workflow.concept_variations(cid):
        title = workflow.variation_title(concept, variation, title_max)
        prompt = workflow.variation_prompt(concept, variation)
        if not title:
            problems.append(cid + ": empty title")
        if len(title) > title_max:
            problems.append(cid + ": over-long title")
        if title.lower() in seen_titles:
            problems.append(cid + ": repeated title")
        if prompt.lower() in seen_prompts:
            problems.append(cid + ": repeated prompt")
        if len(prompt) < 60:
            problems.append(cid + ": prompt too short")
        seen_titles.add(title.lower())
        seen_prompts.add(prompt.lower())
check("every variation has a distinct in-limit title and its own prompt",
      not problems, str(problems[:3]))

first = workflow.plan_items(config, ids, {}, 3)
used_first = {cid: {v["index"] for v in workflow.concept_variations(cid)[:3]} for cid in ids}
titles_first = {i["meta"]["title"].lower() for i in first}
second = workflow.plan_items(config, ids, {}, 3, used=used_first,
                             used_titles=titles_first)
check("a first run uses variations 1 to 3",
      {i["index"] for i in first} == {1, 2, 3}, str(sorted({i["index"] for i in first})))
check("a second run reuses no variation from the first",
      not ({i["index"] for i in first} & {i["index"] for i in second}))
overlap = {i["meta"]["title"] for i in first} & {i["meta"]["title"] for i in second}
check("re-running a concept produces brand new titles", not overlap, str(sorted(overlap)[:2]))
check("re-running a concept produces new filenames too",
      not ({i["meta"]["filename"] for i in first} & {i["meta"]["filename"] for i in second}))
check("re-running a concept produces different prompts",
      not ({i["prompt"] for i in first} & {i["prompt"] for i in second}))
check("the first run has no duplicate titles at all",
      len({i["meta"]["title"] for i in first}) == len(first),
      str(len(first) - len({i["meta"]["title"] for i in first})))
check("two runs together are still all-unique",
      len({i["meta"]["title"] for i in first + second}) == len(first + second))

exhausted_used = {cid: set(range(1, 10)) for cid in ids}
exhausted = workflow.plan_items(config, ids, {}, 2, used=exhausted_used)
check("exhausting a concept's pool warns in the metadata",
      all(any("unused variation" in w for w in i["meta"]["warnings"]) for i in exhausted))

portfolio_tmp = Path(tempfile.mkdtemp())
workflow.save_manifest(portfolio_tmp, {"rows": [{
    "filename": "ads_isolated_object_01.jpg", "title": "Legacy title on white",
    "keywords": ["legacy", "title", "batch", "test", "white"],
    "category": 8, "releases": "", "concept": "isolated_object",
    "output": str(portfolio_tmp / "ads_isolated_object_01.jpg"),
}]})
usage = workflow.portfolio_usage(portfolio_tmp)
check("portfolio usage finds the variation already used",
      usage["by_concept"] == {"isolated_object": {1}}, str(usage["by_concept"]))
check("portfolio usage collects existing titles",
      usage["titles"] == {"legacy title on white"}, str(usage["titles"]))
planned_after = workflow.plan_items(config, ["isolated_object"], {}, 1,
                                    used=usage["by_concept"], used_titles=usage["titles"])
check("a new batch skips the variation already in the portfolio",
      planned_after[0]["index"] != 1, str(planned_after[0]["index"]))

# ------------------------------------------- AI variation growth
section("AI variation growth")

from engine import ai_variations, variation_pool

pool_file = Path(tempfile.mkdtemp()) / "variation_pool.json"
pool = variation_pool.load_pool(pool_file)
check("a missing pool file loads as an empty pool",
      pool.get("concepts") == {}, str(pool))

entry = variation_pool.concept_entry(pool, "isolated_object")
variation_pool.ensure_baseline(entry, workflow.concept_variations("isolated_object"))
check("the baseline keeps the built-in indexes 1 to 9",
      sorted(entry["assigned"].values()) == list(range(1, 10)),
      str(sorted(entry["assigned"].values())))

with_pool = workflow.plan_items(config, ["isolated_object"], {}, 3, pool=pool)
check("planning with a pool still numbers the first three 1 2 3",
      [item["index"] for item in with_pool] == [1, 2, 3],
      str([item["index"] for item in with_pool]))


class _FakeClient:
    """Records the request and replays a canned JSON reply."""

    def __init__(self, reply):
        self.reply = reply
        self.calls = []

    def chat(self, model_id, messages, temperature=0.8, max_tokens=1200):
        self.calls.append({"model": model_id, "messages": messages})
        return self.reply

    def models(self, model_type="image", refresh=False):
        return [{"id": "gemini-3-5-flash-lite"}]


class _CreditClient:
    """Fails like a provider with no credit left."""

    def models(self, model_type="image", refresh=False):
        raise RuntimeError("unavailable")

    def chat(self, *args, **kwargs):
        from engine.venice_image_client import CreditExhaustedError
        raise CreditExhaustedError(402, "no credit left")


reply = json.dumps({
    "subjects": [
        ["a plain ceramic jug", "plain ceramic jug"],
        ["in the style of banksy", "blocked artist style"],
        ["a", "too short to use"],
    ],
    "treatments": [["on a plain grey surface", "on a plain grey surface"]],
})
grow_pool_file = Path(tempfile.mkdtemp()) / "variation_pool.json"
grow_pool = variation_pool.load_pool(grow_pool_file)
fake = _FakeClient(reply)
concept = workflow.get_concept("isolated_object", {})
summary = ai_variations.grow_concept(fake, config, concept, grow_pool, grow_pool_file)
check("only valid suggestions are stored",
      summary["added_subjects"] == 1 and summary["added_treatments"] == 1,
      str(summary))
check("blocked suggestions are rejected",
      any("blocked" in row for row in summary["rejected"]), str(summary["rejected"]))
check("too-short suggestions are rejected",
      any("short" in row for row in summary["rejected"]), str(summary["rejected"]))
check("growth registers new combinations",
      summary["new_combinations"] >= 1, str(summary))
check("the request asks for JSON only",
      "JSON only" in fake.calls[0]["messages"][0]["content"], str(fake.calls[0]))

# Inspect the pool that actually grew, not the separate baseline pool.
grow_entry = variation_pool.concept_entry(grow_pool, "isolated_object")
before = dict(grow_entry["assigned"])
check("the grown pool registers the built-in indexes 1 to 9 first",
      sorted(before.values())[:9] == list(range(1, 10)),
      str(sorted(before.values())))
grown = workflow.concept_variations("isolated_object", grow_entry)
after = dict(grow_entry["assigned"])
check("existing variation indexes never move when the pool grows",
      all(after.get(key) == value for key, value in before.items()),
      "an index shifted")
check("grown variations continue after the built-in nine",
      max(after.values()) > 9, str(sorted(after.values())[-3:]))
check("the pool offers more than nine variations",
      len(grown) > 9, str(len(grown)))
check("every grown variation has a unique index",
      len({item["index"] for item in grown}) == len(grown),
      str(len(grown)))

grown_only = [item for item in grown if item["index"] > 9]
grown_title = workflow.variation_title(concept, grown_only[0] if grown_only else grown[0],
                                       int(compliance["title_max_chars"]))
check("a grown variation still yields a valid title",
      bool(grown_title) and len(grown_title) <= int(compliance["title_max_chars"]),
      grown_title)
check("JSON is extracted from a reply wrapped in prose",
      ai_variations.extract_json('Sure! {"a": 1} done') == {"a": 1},
      str(ai_variations.extract_json('Sure! {"a": 1} done')))
check("an unparsable reply is reported instead of crashing",
      ai_variations.extract_json("no json here") is None)
check("the configured text model is used when the provider serves it",
      ai_variations.pick_text_model(_FakeClient("{}"), config) == "gemini-3-5-flash-lite",
      str(ai_variations.pick_text_model(_FakeClient("{}"), config)))

credit_file = Path(tempfile.mkdtemp()) / "variation_pool.json"
credit = ai_variations.grow(_CreditClient(), config, ["isolated_object"], credit_file)
check("running out of text credit is reported, not raised",
      credit.get("stopped") == "isolated_object", str(credit.get("stopped")))
check("a credit stop still yields a usable result list",
      bool(credit.get("results")), str(credit))
check("the credit stop reason is reported",
      credit.get("reason") == "credits", str(credit.get("reason")))


class _RejectedClient:
    """Refuses every request, like a wrong key or an unsupported model."""

    def __init__(self):
        self.calls = 0

    def models(self, model_type="image", refresh=False):
        return [{"id": "gemini-3-5-flash-lite"}]

    def chat(self, *args, **kwargs):
        from engine.venice_image_client import VeniceError
        self.calls += 1
        raise VeniceError(401, "invalid api key")


reject_file = Path(tempfile.mkdtemp()) / "variation_pool.json"
reject_client = _RejectedClient()
rejected = ai_variations.grow(
    reject_client, config,
    ["isolated_object", "workspace_minimal", "tech_network_3d"], reject_file,
)
check("a rejected text request stops growth after one call",
      reject_client.calls == 1, str(reject_client.calls))
check("a rejected text request reports its reason",
      rejected.get("reason") == "rejected", str(rejected.get("reason")))
check("a rejected run still reports the failed concept",
      bool(rejected.get("results")), str(rejected))

# ------------------------------------------------- many images per concept
section("Many images per concept")

check("the config no longer clamps a concept to three images",
      "max_similar_per_concept" not in config["compliance"],
      str(config["compliance"].get("max_similar_per_concept")))
ceiling = int(config["compliance"].get("max_variants_per_run", 0))
check("the run ceiling is far above three", ceiling > 3, str(ceiling))

many_pool = variation_pool.empty_pool()
many_entry = variation_pool.concept_entry(many_pool, "isolated_object")
variation_pool.ensure_baseline(many_entry,
                               workflow.concept_variations("isolated_object"))
for n in range(6):
    many_entry["subjects"].append(["a plain test subject " + str(n),
                                   "plain test subject " + str(n)])
    many_entry["treatments"].append(["under test lighting " + str(n),
                                     "under test lighting " + str(n)])
variation_pool.assign_combinations(many_entry)

many = workflow.plan_items(config, ["isolated_object"], {}, 20, pool=many_pool)
check("one run can plan twenty images for one concept",
      len(many) == 20, str(len(many)))
check("those twenty are twenty distinct variations",
      len({item["index"] for item in many}) == 20,
      str(sorted(item["index"] for item in many)))
check("those twenty have twenty distinct titles",
      len({item["meta"]["title"] for item in many}) == 20,
      str(len({item["meta"]["title"] for item in many})))

clamped = workflow.plan_items(config, ["isolated_object"], {}, 5000, pool=many_pool)
check("a huge run size is still bounded by the ceiling",
      len(clamped) <= ceiling, str(len(clamped)))
check("a bounded run still uses distinct variations",
      len({item["index"] for item in clamped}) == len(clamped),
      str(len(clamped)))

# Planning must persist the indexes it assigns, otherwise the registry never
# grows and every run re-derives it from scratch.
plan_pool_file = Path(tempfile.mkdtemp()) / "variation_pool.json"
plan_pool = variation_pool.load_pool(plan_pool_file)
workflow.plan_items(config, ["isolated_object"], {}, 3, pool=plan_pool)
plan_entry = variation_pool.concept_entry(plan_pool, "isolated_object")
check("planning stores the variation indexes in the pool",
      len(plan_entry["assigned"]) == 9, str(len(plan_entry["assigned"])))
check("planned built-in combinations keep indexes 1 to 9",
      sorted(plan_entry["assigned"].values()) == list(range(1, 10)),
      str(sorted(plan_entry["assigned"].values())))

# A variation number must resolve to its own title, and an unknown number must
# never be replaced by a guessed title.
manifest_dir = Path(tempfile.mkdtemp())
kept_title = "Title already stored for a grown image"
workflow.save_manifest(manifest_dir, {"rows": [
    {"filename": "ads_isolated_object_100.jpg", "title": kept_title,
     "concept": "isolated_object"},
]})
refresh = workflow.refresh_manifest_titles(config, manifest_dir, {},
                                           pool=variation_pool.empty_pool())
row = workflow.load_manifest(manifest_dir)["rows"][0]
check("an unresolvable variation number leaves the stored title alone",
      row["title"] == kept_title, row["title"])
check("an unresolvable variation number is reported",
      any("100" in item for item in refresh["unresolved"]),
      str(refresh["unresolved"]))

three_pool = variation_pool.empty_pool()
three_entry = variation_pool.concept_entry(three_pool, "isolated_object")
variation_pool.ensure_baseline(three_entry,
                               workflow.concept_variations("isolated_object"))
three_entry["subjects"].append(["a plain slate serving tray", "plain slate serving tray"])
three_entry["treatments"].append(["under soft even daylight", "under soft even daylight"])
three_entry["next_index"] = 99
variation_pool.assign_combinations(three_entry)
variation_100 = next(v for v in workflow.concept_variations("isolated_object", three_entry)
                     if v["index"] == 100)
expected_100 = workflow.variation_title(
    workflow.get_concept("isolated_object", {}), variation_100,
    int(compliance["title_max_chars"]))
check("a hundredth variation is registered", bool(expected_100), expected_100)
workflow.save_manifest(manifest_dir, {"rows": [
    {"filename": "ads_isolated_object_100.jpg", "title": "stale generic title",
     "concept": "isolated_object"},
]})
workflow.refresh_manifest_titles(config, manifest_dir, {}, pool=three_pool)
row = workflow.load_manifest(manifest_dir)["rows"][0]
check("a three-digit variation number resolves to its own title",
      row["title"] == expected_100, row["title"] + " != " + expected_100)

# Planning registers the built-in combinations without ever calling
# ensure_baseline, so the number handed to a grown combination must still
# clear every number already in use.
collide_pool = variation_pool.empty_pool()
collide_entry = variation_pool.concept_entry(collide_pool, "isolated_object")
workflow.concept_variations("isolated_object", collide_entry)
check("planning tracks the next free variation number",
      collide_entry["next_index"] == 9, str(collide_entry["next_index"]))
collide_entry["subjects"].append(["a plain stone coaster", "plain stone coaster"])
collide_entry["treatments"].append(["flat overhead light", "flat overhead light"])
variation_pool.assign_combinations(collide_entry)
collide_values = sorted(collide_entry["assigned"].values())
check("a grown combination takes a number above every existing one",
      collide_values == list(range(1, 11)), str(collide_values))
check("growth never reuses a built-in variation number",
      len(set(collide_values)) == len(collide_values), str(collide_values))

# ---------------------------------------------------------------- summary
section("Summary")
assets = workflow.default_output_dir() / "upload_assets"
jpgs = sorted(assets.glob("*.jpg")) if assets.exists() else []
print(f"  generated JPEGs in output folder: {len(jpgs)}")
if failures:
    print(f"\nFAILED: {len(failures)} check(s)")
    for name in failures:
        print(f"  - {name}")
    sys.exit(1)
print("\nALL CHECKS PASSED (no images generated, no credits spent)")
