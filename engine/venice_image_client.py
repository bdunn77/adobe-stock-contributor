"""Venice / Mordiem image-generation client for the Adobe Stock app.

Providers
---------
* **Venice** (``https://api.venice.ai/api/v1``) publishes full per-model
  constraints under ``model_spec.constraints``, so the Adobe resolution policy
  reads live provider data.
* **Mordiem** (``https://api.mordiem.com/api/v1``) is a documented Venice
  pass-through with identical request/response schemas, but its ``/models``
  payload omits constraints. A bundled catalog (``model_catalog.json``) supplies
  them so the same 4 MP policy applies identically to both providers.

Verified endpoints:
    POST /image/generate   -> {"images": ["<base64 png/jpeg>", ...]}
    GET  /models?type=image
Auth:
    Authorization: Bearer <api key>
Header note:
    ``Accept-Encoding: identity`` is always sent, because Mordiem may otherwise
    return a raw zstd body (magic 28 b5 2f fd) that JSON decoding cannot read.

Adobe Stock requires 4-100 megapixels. A model whose output cannot reach 4 MP
natively is refused instead of being silently upscaled, because Adobe lists
upscaling artifacts among its refusal reasons. The decision is made by
``model_policy`` and configured under ``resolution_policy`` in config.yaml.
"""

from __future__ import annotations

import base64
import json
import os
import time
import urllib.error
import urllib.request

from . import model_policy

DEFAULT_BASE_URL = "https://api.venice.ai/api/v1"
DEFAULT_KEY_ENVS = ("API_KEY_VENICE", "VENICE_API_KEY", "API_KEY_A0_VENICE")

# A constraints block is only usable when it carries at least one sizing field.
_SIZING_KEYS = ("resolutions", "aspectRatios", "widthHeightDivisor")


def normalise_catalog(model_catalog):
    """Accept ``{"models": {...}}`` or a plain ``{model_id: constraints}`` map."""
    if not model_catalog or not isinstance(model_catalog, dict):
        return {}
    models = model_catalog.get("models")
    if isinstance(models, dict):
        return {k: v for k, v in models.items() if isinstance(v, dict)}
    return {
        k: v for k, v in model_catalog.items()
        if isinstance(v, dict) and not str(k).startswith("_")
    }


def _has_sizing(constraints):
    return any(constraints.get(key) for key in _SIZING_KEYS)


class VeniceError(Exception):
    def __init__(self, status, message, body=None):
        super().__init__(f"[{status}] {message}")
        self.status = status
        self.body = body


class IneligibleModelError(VeniceError):
    """The model cannot natively reach Adobe Stock's minimum resolution."""


class CreditExhaustedError(VeniceError):
    """The provider refused the request because the account cannot pay for it."""


_CREDIT_MARKERS = (
    "reserve funds",
    "add funds",
    "insufficient",
    "no quota",
    "quota left",
    "out of credit",
    "credits left",
    "credit balance",
    "not enough credit",
    "mcu/mor/usd",
    "payment required",
)


def is_credit_exhausted(status, message) -> bool:
    """True when an error means no more images can be paid for.

    A plain rate limit (429) must still retry, because waiting fixes it.
    A funding failure cannot be fixed by waiting, so it is reported
    separately and stops the batch instead of burning through every
    remaining image.
    """
    if status == 402:
        return True
    if status not in (429, 403):
        return False
    text = str(message).lower()
    return any(marker in text for marker in _CREDIT_MARKERS)


class VeniceImageClient:
    """Thin, retrying wrapper around a Venice-compatible image API."""

    def __init__(self, api_key=None, base_url=DEFAULT_BASE_URL,
                 timeout=180, max_retries=4, key_envs=DEFAULT_KEY_ENVS,
                 policy=None, model_catalog=None, label="venice"):
        self.api_key = api_key
        if not self.api_key:
            for env in key_envs:
                if os.environ.get(env):
                    self.api_key = os.environ[env]
                    break
        if not self.api_key:
            raise VeniceError(
                0,
                f"No API key found for {label}. Set one of: " + ", ".join(key_envs),
            )
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.policy = model_policy.effective_policy(policy)
        self.label = label
        self._catalog = normalise_catalog(model_catalog)
        self._models_cache = None

    # ------------------------------------------------------------------ HTTP
    def _request(self, method, path, payload=None, retry=True):
        url = f"{self.base_url}{path}"
        body = json.dumps(payload).encode("utf-8") if payload is not None else None
        last_err = None
        attempts = self.max_retries if retry else 1
        for attempt in range(attempts):
            req = urllib.request.Request(url, data=body, method=method)
            req.add_header("Authorization", f"Bearer {self.api_key}")
            req.add_header("Content-Type", "application/json")
            req.add_header("Accept", "application/json")
            # Keep bodies plain JSON/SSE: Mordiem can otherwise answer with zstd.
            req.add_header("Accept-Encoding", "identity")
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    raw = resp.read()
                try:
                    return json.loads(raw)
                except json.JSONDecodeError:
                    return {"_raw": raw.decode("utf-8", "ignore")}
            except urllib.error.HTTPError as e:
                raw = e.read().decode("utf-8", "ignore")
                try:
                    err_body = json.loads(raw)
                except json.JSONDecodeError:
                    err_body = {"error": raw[:400]}
                msg = err_body.get("error") or err_body.get("message") or raw[:300]
                if is_credit_exhausted(e.code, msg):
                    # No credit left: retrying cannot help and only wastes time.
                    raise CreditExhaustedError(e.code, str(msg), err_body)
                if e.code in (400, 401, 402, 403, 404, 409, 422):
                    # Non-retryable client errors, surface immediately.
                    raise VeniceError(e.code, str(msg), err_body)
                last_err = VeniceError(e.code, str(msg), err_body)
                if not retry:
                    raise last_err
                wait = min(2 ** attempt * 5, 60)
                print(f"    [retry {attempt + 1}/{attempts}] HTTP {e.code}: {str(msg)[:120]} - waiting {wait}s")
                time.sleep(wait)
            except (urllib.error.URLError, TimeoutError, OSError) as e:
                last_err = VeniceError(0, str(e))
                if not retry:
                    raise last_err
                wait = min(2 ** attempt * 5, 60)
                print(f"    [retry {attempt + 1}/{attempts}] network error: {e} - waiting {wait}s")
                time.sleep(wait)
        raise last_err or VeniceError(0, "request failed")

    # ---------------------------------------------------------------- chat
    def chat(self, model_id, messages, temperature=0.8, max_tokens=1200):
        """One text completion, for building new variation ideas.

        Venice and Mordiem share the OpenAI-compatible /chat/completions
        contract, so the same auth, retry and credit handling apply. The text
        model is billed separately from image models but uses the same key.
        """
        payload = {
            "model": model_id,
            "messages": messages,
            "temperature": float(temperature),
            "max_tokens": int(max_tokens),
        }
        data = self._request("POST", "/chat/completions", payload)
        choices = data.get("choices") or []
        if not choices:
            raise VeniceError(
                0, f"{self.label} returned no choices: {str(data)[:200]}"
            )
        message = choices[0].get("message") or {}
        return message.get("content") or ""

    # ---------------------------------------------------------------- models
    def models(self, model_type="image", refresh=False):
        # Cache per type: image and text lists are different collections and
        # sharing one slot silently returned images when text was requested.
        if not isinstance(self._models_cache, dict):
            self._models_cache = {}
        if self._models_cache.get(model_type) is None or refresh:
            data = self._request("GET", f"/models?type={model_type}")
            self._models_cache[model_type] = (
                data.get("data") or data.get("models") or []
            )
        return self._models_cache[model_type]

    def model_spec(self, model_id):
        for m in self.models():
            if m.get("id") == model_id:
                return m.get("model_spec") or {}
        return {}

    def model_constraints(self, model_id):
        """Constraints for a model: live provider data first, bundled catalog second.

        Mordiem forwards Venice requests but publishes no constraints of its own,
        so the catalog keeps policy decisions identical across providers.
        """
        live = self.model_spec(model_id).get("constraints") or {}
        if _has_sizing(live):
            return live
        return dict(self._catalog.get(model_id) or {})

    def model_eligibility(self, model_id, aspect_ratio=None):
        """Adobe-resolution eligibility for one model, as decided by the policy."""
        constraints = self.model_constraints(model_id)
        if not constraints:
            return {
                "eligible": False,
                "reason": f"model '{model_id}' not found in the {self.label} model list",
                "sizing": None,
                "mode": "ineligible",
                "allowed_tiers": [],
                "aspect_ratios": [],
                "width_height_divisor": 1,
            }
        return model_policy.select_sizing(constraints, aspect_ratio, self.policy,
                                          model_id=model_id)

    def describe_models(self):
        rows = []
        seen = set()
        for m in self.models():
            mid = m.get("id")
            if not mid or mid in seen:
                continue
            seen.add(mid)
            spec = m.get("model_spec") or {}
            constraints = self.model_constraints(mid)
            verdict = model_policy.classify(constraints, self.policy, mid)
            rows.append({
                "id": mid,
                "name": spec.get("name"),
                "resolutions": constraints.get("resolutions"),
                "aspect_ratios": constraints.get("aspectRatios"),
                "prompt_limit": constraints.get("promptCharacterLimit"),
                "adobe_eligible": verdict["eligible"],
                "adobe_sizing": verdict["sizing"],
                "adobe_reason": verdict["reason"],
                "constraints_source": "provider" if _has_sizing(spec.get("constraints") or {}) else "catalog",
            })
        # Catalog-only models: a provider may serve them while listing no spec.
        for mid, constraints in self._catalog.items():
            if mid in seen:
                continue
            seen.add(mid)
            verdict = model_policy.classify(constraints, self.policy, mid)
            rows.append({
                "id": mid,
                "name": None,
                "resolutions": constraints.get("resolutions"),
                "aspect_ratios": constraints.get("aspectRatios"),
                "prompt_limit": constraints.get("promptCharacterLimit"),
                "adobe_eligible": verdict["eligible"],
                "adobe_sizing": verdict["sizing"],
                "adobe_reason": verdict["reason"],
                "constraints_source": "catalog",
            })
        return rows

    def eligible_models(self):
        """Ids of models admitted by the Adobe resolution policy."""
        return [r["id"] for r in self.describe_models() if r["adobe_eligible"]]

    # ----------------------------------------------------------------- image
    def build_payload(self, model, prompt, aspect_ratio=None, steps=None,
                      negative_prompt=None, fmt="png", hide_watermark=True):
        """Build an image request, refusing models below Adobe's minimum.

        Sizing always comes from ``model_policy``:
          * tier models  -> the highest policy-allowed tier (4K by default)
          * pixel models -> explicit width/height sized to ~6 MP
          * aspect-only  -> refused (provider picks ~1 MP)
        """
        c = self.model_constraints(model)
        sizing = model_policy.select_sizing(c, aspect_ratio, self.policy,
                                          model_id=model)
        if not sizing["eligible"]:
            raise IneligibleModelError(
                400,
                f"model '{model}' refused by the Adobe resolution policy: "
                f"{sizing['reason']}",
            )

        payload = {
            "model": model,
            "prompt": prompt,
            "format": fmt,
            "hide_watermark": bool(hide_watermark),
        }

        ars = c.get("aspectRatios") or []
        if aspect_ratio and aspect_ratio in ars:
            payload["aspect_ratio"] = aspect_ratio
        elif ars and c.get("defaultAspectRatio"):
            payload["aspect_ratio"] = c["defaultAspectRatio"]

        if sizing["sizing"] == "resolution":
            payload["resolution"] = sizing["allowed_tiers"][-1]
        elif sizing["sizing"] == "pixels":
            payload["width"] = sizing["width"]
            payload["height"] = sizing["height"]

        if steps:
            max_steps = (c.get("steps") or {}).get("max")
            payload["steps"] = min(int(steps), int(max_steps)) if max_steps else int(steps)

        if negative_prompt:
            payload["negative_prompt"] = negative_prompt

        limit = c.get("promptCharacterLimit")
        if limit and len(prompt) > int(limit):
            payload["prompt"] = prompt[: int(limit) - 1].rstrip()
        return payload

    def generate_b64(self, model, prompt, **kwargs):
        """Generate one image, return (base64_string, raw_response_dict)."""
        payload = self.build_payload(model, prompt, **kwargs)
        try:
            data = self._request("POST", "/image/generate", payload)
        except VeniceError as e:
            # Some models reject negative_prompt: retry once without it.
            if e.status in (400, 422) and "negative_prompt" in payload:
                payload.pop("negative_prompt", None)
                data = self._request("POST", "/image/generate", payload)
            else:
                raise
        images = data.get("images") or []
        if not images and data.get("image"):
            images = [data["image"]]
        if not images:
            raise VeniceError(500, f"No image returned: {str(data)[:300]}")
        img = images[0]
        if isinstance(img, dict):  # defensive: some shapes nest the payload
            img = img.get("b64_json") or img.get("data") or ""
        return img, data

    def generate_to_file(self, model, prompt, out_path, **kwargs):
        b64, _ = self.generate_b64(model, prompt, **kwargs)
        return save_b64(b64, out_path)


def save_b64(b64_data: str, out_path: str) -> str:
    if b64_data.startswith("data:"):
        b64_data = b64_data.split(",", 1)[-1]
    raw = base64.b64decode(b64_data)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(raw)
    return out_path
