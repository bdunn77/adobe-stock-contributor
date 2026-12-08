"""Adobe Stock compliance post-processing for generated images.

Enforces the documented Adobe Stock technical requirements:
  * JPEG output, sRGB colour profile
  * 4 MP minimum, 100 MP maximum
  * AI upscaling target kept at or below ~8 MP (Adobe artist-hub guidance)
  * max 45 MB per file
  * no alpha channel, no embedded text/metadata/watermarks
"""

from __future__ import annotations

import io
import os
from PIL import Image, ImageCms

SRGB_PROFILE = ImageCms.createProfile("sRGB")


def _srgb_icc_bytes():
    return ImageCms.ImageCmsProfile(SRGB_PROFILE).tobytes()


def _flatten_alpha(img: Image.Image) -> Image.Image:
    """Adobe requires JPEG; alpha must be composited (white ground)."""
    if img.mode in ("RGBA", "LA", "PA", "P"):
        img = img.convert("RGBA")
        bg = Image.new("RGB", img.size, (255, 255, 255))
        bg.paste(img, mask=img.split()[-1])
        return bg
    return img.convert("RGB")


def _to_srgb(img: Image.Image) -> Image.Image:
    icc = img.info.get("icc_profile")
    if icc:
        try:
            src = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            return ImageCms.profileToProfile(img, src, SRGB_PROFILE, outputMode="RGB")
        except Exception:
            pass
    return img.convert("RGB")


class ResolutionTooLowError(RuntimeError):
    """The source image is below Adobe's minimum and must not be upscaled."""


def prepare_jpeg(src_path, dst_path, min_mp=4.0, max_mp=100.0,
                 max_ai_mp=8.0, quality=95, max_mb=45.0,
                 subsampling_444=True, allow_upscale=False) -> dict:
    """Convert a generated image into an Adobe-compliant JPEG.

    A source image below Adobe's *min_mp* is REFUSED rather than upscaled.
    Adobe lists upscaling artifacts among its refusal reasons, so the pipeline
    only accepts models that reach the minimum natively.

    *allow_upscale* re-enables the old behaviour for deliberate experiments and
    is off by default; ``allow_ai_upscale`` in config.yaml controls it.

    Returns a metadata dict with final width, height, megapixels and size.
    """
    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    with Image.open(src_path) as raw:
        img = _to_srgb(_flatten_alpha(raw))

    w, h = img.size
    mp = w * h / 1_000_000.0
    scaled = False

    if mp < min_mp:
        if not allow_upscale:
            raise ResolutionTooLowError(
                f"{src_path} is {mp:.2f} MP, below Adobe's {min_mp} MP minimum. "
                f"Refusing to upscale: use a model that reaches 4 MP natively "
                f"(see `generate.py models --eligible`), or set "
                f"compliance.allow_ai_upscale=true to force it."
            )
        # Upscale only as far as Adobe's AI guidance allows.
        target_mp = min(min_mp * 1.05, max_ai_mp)
        scale = (target_mp / mp) ** 0.5
        nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
        img = img.resize((nw, nh), Image.LANCZOS)
        scaled = True
    elif mp > max_mp:
        scale = (max_mp / mp) ** 0.5
        nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
        img = img.resize((nw, nh), Image.LANCZOS)
        scaled = True

    subsampling = 0 if subsampling_444 else 2
    icc = _srgb_icc_bytes()
    q = int(quality)
    final_bytes = b""
    while True:
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=q, subsampling=subsampling,
                 optimize=True, progressive=False, icc_profile=icc)
        final_bytes = buf.getvalue()
        if len(final_bytes) <= max_mb * 1_000_000 or q <= 70:
            break
        q -= 5

    with open(dst_path, "wb") as fh:
        fh.write(final_bytes)

    fw, fh_ = img.size
    return {
        "path": dst_path,
        "width": fw,
        "height": fh_,
        "megapixels": round(fw * fh_ / 1_000_000.0, 3),
        "bytes": len(final_bytes),
        "quality": q,
        "colour_profile": "sRGB",
        "upscaled": scaled,
    }


def verify_jpeg(path, min_mp=4.0, max_mp=100.0, max_mb=45.0) -> dict:
    """Re-open a written JPEG and report whether it meets Adobe limits."""
    size = os.path.getsize(path)
    with Image.open(path) as img:
        w, h = img.size
        fmt = img.format
        mode = img.mode
    mp = w * h / 1_000_000.0
    problems = []
    if fmt != "JPEG":
        problems.append(f"format is {fmt}, must be JPEG")
    if mp < min_mp - 0.001:
        problems.append(f"{mp:.2f} MP below {min_mp} MP minimum")
    if mp > max_mp + 0.001:
        problems.append(f"{mp:.2f} MP above {max_mp} MP maximum")
    if size > max_mb * 1_000_000:
        problems.append(f"{size / 1e6:.1f} MB above {max_mb} MB maximum")
    return {
        "path": path,
        "width": w, "height": h, "megapixels": round(mp, 3),
        "bytes": size, "format": fmt, "mode": mode,
        "ok": not problems, "problems": problems,
    }