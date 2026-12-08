"""Adobe Stock resolution policy for Venice image models.

Only models that can reach Adobe Stock's 4 megapixel minimum **natively** are
allowed into the pipeline, so generated files never depend on heavy AI
upscaling. Adobe lists over-upscaling artifacts ("do not upscale to fix
quality") among its refusal reasons, and its generative-AI guidance caps AI
upscaling at roughly 6-8 MP.

Adobe limits enforced elsewhere in the pipeline: JPEG, sRGB, 4-100 MP, max
45 MB, title <= 70 chars, <= 49 keywords, category 1-21.

Venice sizing model (from ``GET /models?type=image`` -> ``model_spec.constraints``)
--------------------------------------------------------------------------------
* ``resolution`` sizing - ``constraints.resolutions = ["1K","2K","4K"]``.
  The request carries ``"resolution": "<tier>"`` plus an aspect ratio.
* ``pixels`` sizing - no ``resolutions`` and no ``aspectRatios``, but a
  ``constraints.widthHeightDivisor``. The request carries explicit
  ``width``/``height`` (example: ``venice-sd35``, divisor 16).
* ``aspect_only`` sizing - ``constraints.aspectRatios`` but no ``resolutions``.
  The provider picks the pixel size and the caller cannot control it.

Why only the 4K tier qualifies (Venice publishes no tier -> pixel table)
-----------------------------------------------------------------------
* A **4K** tier is at least ``3840x2160 = 8.3 MP`` in the most conservative
  reading and at most ``4096x9557 = 39 MP`` for the widest supported ratio, so
  it always lands inside Adobe's 4-100 MP window.
* A **2K** ceiling is ambiguous - ``2048x2048 = 4.2 MP`` but
  ``2560x1440 = 3.7 MP`` - so it cannot *guarantee* the 4 MP minimum.
* An **aspect-ratio-only** model defaults to about 1 MP and would need 4x
  upscaling, so it is excluded.

Every threshold here is a policy default sourced from
``config.yaml -> resolution_policy`` and can be relaxed deliberately; none of
it is presented as a hard-coded provider fact.
"""

from __future__ import annotations

from math import sqrt

TIER_RANK = {"1K": 1, "2K": 2, "4K": 3}

# Conservative pixel floors per tier. Used only to explain eligibility, never
# to size a request, because Venice does not publish a tier -> pixel table.
TIER_CONSERVATIVE_MIN_SIDE = {"1K": 1024, "2K": 2048, "4K": 3840}

DEFAULT_POLICY = {
    "allowed_resolution_tiers": ["4K"],
    "target_pixel_model_megapixels": 6.0,
    "allow_pixel_based_models": True,
    "allow_aspect_ratio_only_models": False,
    "excluded_models": [],
    "banned_content_models": [],
}


def parse_aspect(aspect_ratio):
    """Return (width_ratio, height_ratio); fall back to square."""
    try:
        w_ratio, h_ratio = (float(part) for part in str(aspect_ratio).split(":"))
        if w_ratio <= 0 or h_ratio <= 0:
            raise ValueError
        return w_ratio, h_ratio
    except Exception:
        return 1.0, 1.0


def pixel_size_for_mp(aspect_ratio, target_mp, divisor=1):
    """Width/height that give *target_mp* megapixels at *aspect_ratio*.

    Dimensions are rounded to the model's declared ``widthHeightDivisor``.
    """
    divisor = max(1, int(divisor or 1))
    w_ratio, h_ratio = parse_aspect(aspect_ratio)
    area = float(target_mp) * 1_000_000.0
    h = sqrt(area * h_ratio / w_ratio)
    w = h * w_ratio / h_ratio
    w = max(divisor, int(round(w / divisor)) * divisor)
    h = max(divisor, int(round(h / divisor)) * divisor)
    return w, h


def megapixels(width, height):
    return float(width) * float(height) / 1_000_000.0


def conservative_min_megapixels(tier):
    """Worst-case megapixels for a tier (base on the long side, 16:9 ratio)."""
    base = TIER_CONSERVATIVE_MIN_SIDE.get(str(tier).upper())
    if not base:
        return 0.0
    return base * (base * 9.0 / 16.0) / 1_000_000.0


def effective_policy(policy):
    """Merge caller policy over the defaults, ignoring null values."""
    merged = dict(DEFAULT_POLICY)
    if policy:
        merged.update({k: v for k, v in policy.items() if v is not None})
    return merged


def highest_allowed_tier(resolutions, policy):
    """Highest tier a model offers that the policy also permits."""
    allowed = {str(t).upper() for t in (policy.get("allowed_resolution_tiers") or [])}
    usable = [r for r in (resolutions or []) if str(r).upper() in allowed]
    if not usable:
        return None
    return max(usable, key=lambda t: TIER_RANK.get(str(t).upper(), 0))


def classify(constraints, policy=None, model_id=None):
    """Decide whether a model can natively satisfy Adobe's 4 MP minimum.

    Returns a dict with ``eligible``, ``reason``, ``sizing``, ``max_tier``,
    ``allowed_tiers``, ``aspect_ratios`` and ``width_height_divisor``.

    *model_id* enables the config-driven exclusions: non-generative endpoints
    (editors, upscalers, background removers) and models whose output Adobe
    refuses outright (adult material).
    """
    policy = effective_policy(policy)
    constraints = constraints or {}

    resolutions = [str(r) for r in (constraints.get("resolutions") or [])]
    aspect_ratios = [str(a) for a in (constraints.get("aspectRatios") or [])]
    divisor = int(constraints.get("widthHeightDivisor") or 1)

    info = {
        "sizing": None,
        "max_tier": None,
        "allowed_tiers": [],
        "aspect_ratios": aspect_ratios,
        "width_height_divisor": divisor,
        "eligible": False,
        "reason": "",
    }

    if model_id:
        if model_id in set(policy.get("excluded_models") or []):
            info["reason"] = (
                "not a text-to-image model (editor/upscaler endpoint); "
                "cannot create stock imagery"
            )
            return info
        if model_id in set(policy.get("banned_content_models") or []):
            info["reason"] = (
                "content Adobe Stock refuses outright (adult material); "
                "excluded regardless of resolution"
            )
            return info

    if resolutions:
        info["sizing"] = "resolution"
        best = max(resolutions, key=lambda t: TIER_RANK.get(t.upper(), 0))
        info["max_tier"] = best.upper()
        allowed = highest_allowed_tier(resolutions, policy)
        if allowed:
            info["eligible"] = True
            info["allowed_tiers"] = [allowed]
            info["reason"] = (
                f"{best.upper()} tier available; requesting {allowed} "
                f"(>= {conservative_min_megapixels(allowed):.1f} MP in the worst case)"
            )
        else:
            required = "/".join(policy["allowed_resolution_tiers"])
            info["reason"] = (
                f"highest tier is {best.upper()}, below the required {required} "
                f"tier; a {best.upper()} ceiling cannot guarantee Adobe's "
                f"{conservative_min_megapixels(required):.1f} MP minimum "
                f"({best.upper()} floor is only "
                f"{conservative_min_megapixels(best):.1f} MP)"
            )
        return info

    if not aspect_ratios:
        # Positive evidence of image-generation capability is required here. A
        # model that declares no sizing support at all (language, speech, video
        # or unknown ids) must never be treated as a pixel-based generator, or
        # an unrelated model could be selected and only fail at request time.
        # Providers declare pixel sizing through ``widthHeightDivisor``.
        if constraints.get("widthHeightDivisor") is None:
            info["reason"] = (
                "no image sizing constraints declared; this is not a "
                "text-to-image model"
            )
            return info
        info["sizing"] = "pixels"
        if policy["allow_pixel_based_models"]:
            info["eligible"] = True
            info["reason"] = (
                "pixel-based sizing; explicit width/height is requested for "
                f"~{float(policy['target_pixel_model_megapixels']):.1f} MP"
            )
        else:
            info["reason"] = "pixel-based models disabled by resolution policy"
        return info

    info["sizing"] = "aspect_only"
    if policy["allow_aspect_ratio_only_models"]:
        info["eligible"] = True
        info["reason"] = "aspect-ratio-only model permitted by resolution policy"
    else:
        info["reason"] = (
            "aspect-ratio-only sizing: the provider picks the output size "
            "(about 1 MP) and it cannot reach 4 MP without heavy upscaling"
        )
    return info


def select_sizing(constraints, aspect_ratio, policy=None,
                  min_megapixels=4.0, max_ai_megapixels=8.0, model_id=None):
    """Pick the concrete Venice sizing parameters for one request.

    Returns the ``classify`` result plus either ``resolution`` (tier-based
    models) or ``width``/``height`` (pixel-based models).
    """
    policy = effective_policy(policy)
    result = classify(constraints, policy, model_id)
    result["mode"] = "ineligible" if not result["eligible"] else result["sizing"]

    if not result["eligible"]:
        return result

    if result["sizing"] == "resolution":
        result["resolution"] = result["allowed_tiers"][-1]
        result["aspect_ratio"] = aspect_ratio
        return result

    target = float(policy.get("target_pixel_model_megapixels", 6.0))
    target = min(max(target, min_megapixels * 1.05), max_ai_megapixels)
    width, height = pixel_size_for_mp(aspect_ratio or "1:1", target,
                                      result["width_height_divisor"])
    result.update({
        "width": width,
        "height": height,
        "aspect_ratio": aspect_ratio,
        "target_megapixels": round(megapixels(width, height), 3),
    })
    return result
