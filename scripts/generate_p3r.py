#!/usr/bin/env python3
"""
Persona 3 Reload Smooth 20 FPS Animated WebP + 60 FPS Vector SVG Builder for GitHub README.

Architecture:
- 4 Makoto Character Menu Panels (Hero, Equip, Projects, Config):
  Native 20 FPS Animated WebP composited directly from smooth ping-pong Drive video clips
  + crisp pre-rendered transparent RGBA vector UI overlays + smooth 20 FPS animated effects
  (live Date/Moon HUD, cycling command menu, sheen sweeps, rising shards, MP3/Tarot aura,
  and Color Your Night audio equalizer). Zero browser SVG-mask CPU lag!
- 2 Pure-Vector Panels (Skill Languages, GitHub Stats Triangle) + 14 Clickable Buttons:
  Pure 60 FPS GPU-accelerated CSS-animated SVGs with embedded subsetted OFL open-source fonts.
- Live telemetry mode (--fetch-github): queries GitHub GraphQL/REST API + computes real
  astronomical Moon Phase & Date, ready for daily GitHub Actions auto-sync.

Usage:
    python scripts/generate_p3r.py
    python scripts/generate_p3r.py --fetch-github
    python scripts/generate_p3r.py --fetch-github --daily-only
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import io
import json
import math
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path
from typing import Any

import numpy as np
from fontTools import subset as ft_subset
from PIL import Image, ImageDraw, ImageFont, ImageSequence

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "profile.json"
FONTS_DIR = ROOT / "fonts"
SRC_DIR = ROOT / "assets" / "source"
OV_DIR = SRC_DIR / "overlays"
OUT_DIR = ROOT / "assets"
BTN_DIR = OUT_DIR / "buttons"

# Persona 3 Reload Verified In-Game Color Tokens
C_CYAN = "#18E0F8"
C_CYAN_SOFT = "#5CEBFF"
C_AZURE = "#1BB8FF"
C_BLUE = "#0044E5"
C_NAVY = "#09184D"
C_NAVY_DEEP = "#050C2B"
C_CONFIG_BG = "#0E173B"
C_STATS_BG = "#1E2333"
C_WHITE = "#FFFFFF"
C_INK = "#060B1E"
C_RED = "#E6001D"
C_MAGENTA = "#FF2978"
C_GOLD = "#F5D838"

FONT_SPECS: dict[str, tuple[str, int, str]] = {
    "P3Display": ("BarlowCondensed-ExtraBoldItalic.ttf", 800, "italic"),
    "P3CondBold": ("BarlowCondensed-Bold.ttf", 700, "normal"),
    "P3CondItalic": ("BarlowCondensed-BoldItalic.ttf", 700, "italic"),
    "P3SansSemi": ("Barlow-SemiBold.ttf", 600, "normal"),
    "P3SansBold": ("Barlow-Bold.ttf", 700, "normal"),
    "P3SansBoldIt": ("Barlow-BoldItalic.ttf", 700, "italic"),
    "P3Mono": ("IBMPlexMono-Bold.ttf", 700, "normal"),
    "P3MonoMed": ("IBMPlexMono-Medium.ttf", 500, "normal"),
}

_FONT_CACHE: dict[tuple[str, str], str] = {}
_IMG_CACHE: dict[tuple[str, int, int, str, int], str] = {}


def load_config() -> dict[str, Any]:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def embed_font_css(aliases: list[str], extra_chars: str = "") -> str:
    base_chars = "".join(chr(c) for c in range(32, 127)) + "·★—↗•©♫◆"
    charset = "".join(sorted(set(base_chars + extra_chars)))
    rules: list[str] = []
    for alias in aliases:
        cache_key = (alias, charset)
        if cache_key not in _FONT_CACHE:
            fname, weight, style = FONT_SPECS[alias]
            font_path = FONTS_DIR / fname
            options = ft_subset.Options()
            options.layout_features = ["kern", "liga"]
            options.desubroutinize = True
            font = ft_subset.load_font(str(font_path), options)
            subsetter = ft_subset.Subsetter(options=options)
            subsetter.populate(text=charset)
            subsetter.subset(font)
            buf = io.BytesIO()
            font.save(buf)
            b64 = base64.b64encode(buf.getvalue()).decode("ascii")
            _FONT_CACHE[cache_key] = (
                f"@font-face{{font-family:'{alias}';font-weight:{weight};font-style:{style};"
                f"src:url('data:font/ttf;base64,{b64}') format('truetype');}}"
            )
        rules.append(_FONT_CACHE[cache_key])
    return "\n    ".join(rules)


def embed_image(filename: str, max_w: int, max_h: int = 0, fmt: str = "JPEG", quality: int = 84) -> str:
    key = (filename, max_w, max_h, fmt, quality)
    if key in _IMG_CACHE:
        return _IMG_CACHE[key]
    img = Image.open(SRC_DIR / filename)
    if max_h > 0:
        img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    else:
        ratio = max_w / img.width
        if ratio < 1.0:
            img = img.resize((max_w, int(round(img.height * ratio))), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    if fmt.upper() == "PNG":
        img.convert("RGBA").save(buf, format="PNG", optimize=True)
        mime = "image/png"
    else:
        img.convert("RGB").save(buf, format="JPEG", quality=quality, optimize=True, progressive=True)
        mime = "image/jpeg"
    uri = f"data:{mime};base64,{base64.b64encode(buf.getvalue()).decode('ascii')}"
    _IMG_CACHE[key] = uri
    return uri


def compute_moon_phase(now_utc: dt.datetime) -> tuple[float, str]:
    ref = dt.datetime(2000, 1, 6, 18, 14, tzinfo=dt.timezone.utc)
    synodic_month = 29.53058867
    days = (now_utc - ref).total_seconds() / 86400.0
    phase = (days % synodic_month) / synodic_month
    if phase < 0.04 or phase >= 0.96:
        label = "NEW MOON"
    elif phase < 0.22:
        label = "WAXING CRESCENT"
    elif phase < 0.28:
        label = "HALF MOON"
    elif phase < 0.46:
        label = "WAXING GIBBOUS"
    elif phase < 0.54:
        label = "FULL MOON"
    elif phase < 0.72:
        label = "WANING GIBBOUS"
    elif phase < 0.78:
        label = "HALF MOON"
    else:
        label = "WANING CRESCENT"
    return phase, label


def fetch_github_stats(username: str, fallback: dict[str, Any]) -> dict[str, Any]:
    stats = json.loads(json.dumps(fallback))
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    headers = {"User-Agent": "P3R-Profile-Builder/2.0"}

    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            followers { totalCount }
            repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
              totalCount
              nodes {
                name
                stargazerCount
                languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
                  edges { size node { name } }
                }
              }
            }
            contributionsCollection {
              contributionCalendar { totalContributions }
            }
          }
        }
        """
        payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={**headers, "Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            u = data["data"]["user"]
            nodes = u["repositories"]["nodes"]
            stats["commits_year"] = int(u["contributionsCollection"]["contributionCalendar"]["totalContributions"])
            stats["public_repos"] = int(u["repositories"]["totalCount"])
            stats["followers"] = int(u["followers"]["totalCount"])
            stats["total_stars"] = sum(int(n["stargazerCount"]) for n in nodes)
            stats["level"] = max(1, stats["public_repos"])
            lang_bytes: dict[str, int] = {}
            ignore_langs = {"HTML", "CSS", "Blade", "Batchfile", "Makefile", "Dockerfile", "Shell"}
            for n in nodes:
                for edge in n["languages"]["edges"]:
                    lname = edge["node"]["name"]
                    if lname in ignore_langs:
                        continue
                    lang_bytes[lname] = lang_bytes.get(lname, 0) + int(edge["size"])
            total_b = sum(lang_bytes.values()) or 1
            top = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:6]
            stats["top_languages"] = [
                {"name": name, "pct": max(1, round(sz * 100 / total_b))} for name, sz in top
            ]
            return stats
        except Exception as exc:
            print(f"[warn] GraphQL fetch failed, falling back to REST: {exc}")

    try:
        req_u = urllib.request.Request(f"https://api.github.com/users/{username}", headers=headers)
        with urllib.request.urlopen(req_u, timeout=15) as r:
            u = json.loads(r.read().decode("utf-8"))
        stats["public_repos"] = int(u.get("public_repos", stats["public_repos"]))
        stats["followers"] = int(u.get("followers", stats["followers"]))
        stats["level"] = max(1, stats["public_repos"])

        req_r = urllib.request.Request(
            f"https://api.github.com/users/{username}/repos?per_page=100&type=owner", headers=headers
        )
        with urllib.request.urlopen(req_r, timeout=15) as r:
            repos = json.loads(r.read().decode("utf-8"))
        stats["total_stars"] = sum(int(x.get("stargazers_count", 0)) for x in repos if not x.get("fork"))

        req_c = urllib.request.Request(f"https://github.com/users/{username}/contributions", headers=headers)
        with urllib.request.urlopen(req_c, timeout=15) as r:
            chtml = r.read().decode("utf-8", errors="replace")
        m = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", chtml)
        if m:
            stats["commits_year"] = int(m.group(1).replace(",", ""))
    except Exception as exc:
        print(f"[warn] Public REST fetch skipped, using fallback stats: {exc}")

    return stats


# =============================================================================
# SHARED PILLOW HELPERS FOR 20 FPS ANIMATED WEBP COMPOSITING
# =============================================================================
def _load_webp_frames(path: Path) -> list[Image.Image]:
    im = Image.open(path)
    return [f.convert("RGB") for f in ImageSequence.Iterator(im)]


def _make_horizontal_feather_mask(w: int, h: int, side: str, fade_px: int) -> Image.Image:
    """Create crisp linear alpha mask ('left' or 'right') for seamless compositing."""
    ramp = np.full(w, 255, dtype=np.uint8)
    n = min(fade_px, w)
    grad = np.linspace(0, 255, n, dtype=np.uint8)
    if side == "left":
        ramp[:n] = grad
    else:
        ramp[w - n :] = grad[::-1]
    return Image.fromarray(np.tile(ramp, (h, 1)), mode="L")


def _make_radial_glow(radius: int, rgb: tuple[int, int, int], max_alpha: int) -> Image.Image:
    """Create smooth radial aura RGBA image."""
    d = radius * 2
    yy, xx = np.ogrid[-radius:radius, -radius:radius]
    dist = np.sqrt(xx * xx + yy * yy) / float(radius)
    falloff = np.clip(1.0 - dist, 0.0, 1.0) ** 2.2
    alpha = (falloff * max_alpha).astype(np.uint8)
    arr = np.zeros((d, d, 4), dtype=np.uint8)
    arr[:, :, 0], arr[:, :, 1], arr[:, :, 2] = rgb
    arr[:, :, 3] = alpha
    return Image.fromarray(arr, mode="RGBA")


def _draw_hud_plate(now_local: dt.datetime, phase: float, phase_label: str) -> Image.Image:
    """Render razor-sharp 2x-supersampled P3R Date & Astronomical Moon HUD plate."""
    scale = 2
    w, h = 286 * scale, 80 * scale
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Slanted dark navy HUD plate + cyan left accent bar (matches hero top-right x=614..900)
    ox = 614
    poly_main = [(int((x - ox) * scale), int(y * scale)) for x, y in [(642, 14), (886, 14), (876, 68), (628, 68)]]
    poly_cyan = [(int((x - ox) * scale), int(y * scale)) for x, y in [(635, 14), (642, 14), (628, 68), (621, 68)]]
    draw.polygon(poly_main, fill=(5, 12, 43, 224))
    draw.polygon(poly_cyan, fill=(24, 224, 248, 255))

    f_date = ImageFont.truetype(str(FONTS_DIR / "BarlowCondensed-ExtraBoldItalic.ttf"), 30 * scale)
    f_dow = ImageFont.truetype(str(FONTS_DIR / "BarlowCondensed-Bold.ttf"), 13 * scale)
    f_tod = ImageFont.truetype(str(FONTS_DIR / "BarlowCondensed-BoldItalic.ttf"), 15 * scale)
    f_moon = ImageFont.truetype(str(FONTS_DIR / "IBMPlexMono-Bold.ttf"), 9 * scale)

    date_str = f"{now_local.month}/{now_local.day}"
    dow_str = now_local.strftime("%a").upper()
    hour = now_local.hour
    tod = "DARK HOUR" if hour == 0 else ("MORNING" if hour < 12 else ("AFTERNOON" if hour < 17 else "EVENING"))

    draw.text(((650 - ox) * scale, 18 * scale), date_str, font=f_date, fill=(255, 255, 255, 255))
    # White DOW pill
    draw.rectangle([(718 - ox) * scale, 22 * scale, (756 - ox) * scale, 39 * scale], fill=(255, 255, 255, 255))
    draw.text(((737 - ox) * scale, 30 * scale), dow_str, font=f_dow, fill=(5, 12, 43, 255), anchor="mm")
    draw.text(((763 - ox) * scale, 22 * scale), tod, font=f_tod, fill=(92, 235, 255, 255))
    draw.text(((718 - ox) * scale, 45 * scale), phase_label, font=f_moon, fill=(245, 216, 56, 255))

    # Astronomical Moon Phase Disc at (854, 41) r=14.5
    mcx = int((854 - ox) * scale)
    mcy = int(41 * scale)
    mr = int(14.5 * scale)
    # Draw pixel-accurate illuminated lunar disc
    yy, xx = np.ogrid[-mr : mr + 1, -mr : mr + 1]
    in_disc = (xx * xx + yy * yy) <= (mr * mr)
    cos_p = math.cos(2.0 * math.pi * phase)
    # Lit condition on sphere projection: terminator x = +/- sqrt(r^2 - y^2) * cos(2pi*phase)
    edge_x = np.sqrt(np.maximum(0.0, mr * mr - yy * yy)) * abs(cos_p)
    if phase < 0.25:
        lit = xx >= edge_x
    elif phase < 0.5:
        lit = xx >= -edge_x
    elif phase < 0.75:
        lit = xx <= edge_x
    else:
        lit = xx <= -edge_x
    moon_arr = np.zeros((2 * mr + 1, 2 * mr + 1, 4), dtype=np.uint8)
    moon_arr[in_disc] = (20, 35, 78, 255)
    moon_arr[in_disc & lit] = (245, 216, 56, 255)
    # Thin gold rim
    rim = in_disc & ((xx * xx + yy * yy) >= ((mr - 2) * (mr - 2)))
    moon_arr[rim] = (245, 216, 56, 255)
    moon_im = Image.fromarray(moon_arr, mode="RGBA")
    img.alpha_composite(moon_im, (mcx - mr, mcy - mr))

    return img.resize((286, 80), Image.Resampling.LANCZOS)


def _draw_diagonal_sheen(
    canvas: Image.Image,
    clip_box: tuple[int, int, int, int],
    progress: float,
    color: tuple[int, int, int, int] = (24, 224, 248, 86),
    band_w: int = 58,
) -> None:
    """Draw a smooth slanted highlight glint moving across clip_box (x0, y0, x1, y1)."""
    if progress < 0.0 or progress > 1.0:
        return
    x0, y0, x1, y1 = clip_box
    w_box, h_box = x1 - x0, y1 - y0
    sx = -band_w + progress * (w_box + band_w * 2)
    layer = Image.new("RGBA", (w_box, h_box), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.polygon([(sx, 0), (sx + band_w, 0), (sx + band_w - 16, h_box), (sx - 16, h_box)], fill=color)
    canvas.alpha_composite(layer, (x0, y0))


def _save_animated_webp(frames: list[Image.Image], out_path: Path, fps: int = 20, quality: int = 80) -> None:
    frame_ms = int(round(1000.0 / fps))
    frames[0].save(
        out_path,
        format="WEBP",
        save_all=True,
        append_images=frames[1:],
        duration=frame_ms,
        loop=0,
        quality=quality,
        method=4,
    )
    print(f"Built {out_path.relative_to(ROOT)} ({len(frames)} frames @ {fps}fps, {out_path.stat().st_size / 1024:.1f} KB)")


# =============================================================================
# 1. HERO — 20 FPS ANIMATED WEBP (Live Makoto + Cycling P3R Menu + Live HUD)
# =============================================================================
def build_hero_webp(now_local: dt.datetime, phase: float, phase_label: str) -> None:
    w, h = 900, 506
    clip_frames = _load_webp_frames(SRC_DIR / "clip_hero_makoto.webp")  # 78 frames @ 20fps
    ocean_bg = Image.open(OV_DIR / "hero_bg_ocean.png").convert("RGBA")
    ui_states = [Image.open(OV_DIR / f"hero_ui_{i}.png").convert("RGBA") for i in range(5)]
    hud_plate = _draw_hud_plate(now_local, phase, phase_label)
    feather_r = _make_horizontal_feather_mask(436, 506, "right", 44)
    moon_glow = _make_radial_glow(24, (245, 216, 56), 115)

    n = len(clip_frames)
    # Bubble seeds: (x_base, y_start, radius, speed_cycles, is_ring, color)
    bubbles = [
        (386, 480, 5.5, 1.0, True, (92, 235, 255, 195)),
        (420, 495, 3.0, 1.0, False, (255, 255, 255, 180)),
        (680, 470, 5.0, 1.0, True, (92, 235, 255, 185)),
        (755, 455, 3.5, 1.0, False, (92, 235, 255, 175)),
        (820, 430, 6.0, 1.0, True, (92, 235, 255, 190)),
        (852, 390, 2.8, 1.0, False, (255, 255, 255, 180)),
    ]

    out_frames: list[Image.Image] = []
    for i, mf in enumerate(clip_frames):
        t = i / float(n)  # [0, 1) seamless periodic phase!
        canvas = ocean_bg.copy()

        # Composite real 20 FPS Makoto on left with silky right alpha feather
        m_rgba = mf.convert("RGBA")
        m_rgba.putalpha(feather_r)
        canvas.alpha_composite(m_rgba, (0, 0))

        # Smooth sinusoidal volumetric sunlit rays & rising bubbles
        fx = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(fx)
        shift = math.sin(2.0 * math.pi * t) * 26.0
        ray_a = int(34 + 22 * (0.5 + 0.5 * math.sin(2.0 * math.pi * t)))
        d.polygon([(525 + shift, 0), (610 + shift, 0), (465 + shift, 506), (385 + shift, 506)], fill=(24, 224, 248, ray_a))
        d.polygon([(715 - shift * 0.7, 0), (790 - shift * 0.7, 0), (655 - shift * 0.7, 506), (585 - shift * 0.7, 506)], fill=(24, 224, 248, int(ray_a * 0.8)))

        for b_idx, (bx, by0, br, _, is_ring, col) in enumerate(bubbles):
            bt = (t + b_idx * 0.17) % 1.0
            cy = by0 - bt * 260.0
            cx = bx + math.sin(2.0 * math.pi * bt) * 9.0
            alpha_mul = math.sin(math.pi * bt)
            c_dyn = (col[0], col[1], col[2], int(col[3] * alpha_mul))
            bbox = [cx - br, cy - br, cx + br, cy + br]
            if is_ring:
                d.ellipse(bbox, outline=c_dyn, width=2)
            else:
                d.ellipse(bbox, fill=c_dyn)
        canvas.alpha_composite(fx)

        # Cycling P3R active command menu across all 5 slots (EQUIP -> SKILL -> PROJECTS -> STATS -> CONFIG)
        slot_pos = (t * 5.0) % 5.0
        slot_idx = int(slot_pos)
        local_t = slot_pos - slot_idx
        if local_t > 0.88:
            # Smooth 2-frame crossfade into next command slot!
            blend_a = (local_t - 0.88) / 0.12
            next_idx = (slot_idx + 1) % 5
            ov_mix = Image.blend(ui_states[slot_idx], ui_states[next_idx], blend_a)
            canvas.alpha_composite(ov_mix)
        else:
            canvas.alpha_composite(ui_states[slot_idx])

        # Breathing golden Moon halo + crisp live Date/Moon HUD
        halo_a = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(4.0 * math.pi * t))
        glow_scaled = moon_glow.copy()
        ga = glow_scaled.getchannel("A").point(lambda v: int(v * halo_a))
        glow_scaled.putalpha(ga)
        canvas.alpha_composite(glow_scaled, (854 - 24, 41 - 24))
        canvas.alpha_composite(hud_plate, (614, 0))

        out_frames.append(canvas.convert("RGB"))

    _save_animated_webp(out_frames, OUT_DIR / "01_hero_main_menu.webp", fps=20, quality=80)


# =============================================================================
# 2. EQUIP — 20 FPS ANIMATED WEBP (Full-Height Makoto + Water + Sheen)
# =============================================================================
def build_equip_webp() -> None:
    w, h = 900, 496
    clip_frames = _load_webp_frames(SRC_DIR / "clip_equip_makoto.webp")  # 70 frames @ 20fps
    overlay = Image.open(OV_DIR / "equip_ui_overlay.png").convert("RGBA")
    n = len(clip_frames)

    shards = [
        (695, 310, (24, 224, 248, 210), 0.0),
        (788, 285, (255, 41, 120, 210), 0.35),
        (735, 345, (92, 235, 255, 195), 0.68),
    ]

    out_frames: list[Image.Image] = []
    for i, mf in enumerate(clip_frames):
        t = i / float(n)
        canvas = Image.new("RGBA", (w, h), (11, 30, 90, 255))
        canvas.paste(mf, (472, 0))

        # Smooth rising crystal shards over the right animated half
        fx = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(fx)
        for sx, sy0, col, phase_off in shards:
            st = (t + phase_off) % 1.0
            cy = sy0 - st * 145.0
            cx = sx + math.sin(2.0 * math.pi * st) * 7.0
            a = int(col[3] * math.sin(math.pi * st))
            d.polygon([(cx, cy), (cx + 11, cy - 9), (cx + 14, cy + 5)], fill=(col[0], col[1], col[2], a))
        canvas.alpha_composite(fx)

        # Crisp UI overlay on top
        canvas.alpha_composite(overlay)

        # Smooth gliding cyan sheen across the active white 'Backend & APIs' bar (y: 94..136)
        sheen_p = (t * 1.4) - 0.15
        _draw_diagonal_sheen(canvas, (0, 94, 524, 136), sheen_p, color=(24, 224, 248, 80), band_w=64)

        out_frames.append(canvas.convert("RGB"))

    _save_animated_webp(out_frames, OUT_DIR / "02_equip_stack.webp", fps=20, quality=80)


# =============================================================================
# 4. PROJECTS / SOCIAL LINK — 20 FPS ANIMATED WEBP (Makoto Tarot + Shards)
# =============================================================================
def build_projects_webp() -> None:
    w, h = 900, 506
    clip_frames = _load_webp_frames(SRC_DIR / "clip_slink_makoto.webp")  # 42 frames @ 20fps
    overlay = Image.open(OV_DIR / "projects_ui_overlay.png").convert("RGBA")
    feather_l = _make_horizontal_feather_mask(514, 506, "left", 56)
    tarot_glow = _make_radial_glow(68, (92, 235, 255), 145)

    # Pre-build crisp vertical underwater cyan-to-cobalt left backdrop
    yy = np.linspace(0.0, 1.0, h)[:, None]
    r_ch = np.interp(yy, [0, 0.30, 1.0], [44, 8, 0])
    g_ch = np.interp(yy, [0, 0.30, 1.0], [226, 155, 38])
    b_ch = np.interp(yy, [0, 0.30, 1.0], [255, 255, 184])
    bg_arr = np.zeros((h, w, 4), dtype=np.uint8)
    bg_arr[:, :, 0] = r_ch.astype(np.uint8)
    bg_arr[:, :, 1] = g_ch.astype(np.uint8)
    bg_arr[:, :, 2] = b_ch.astype(np.uint8)
    bg_arr[:, :, 3] = 255
    base_bg = Image.fromarray(bg_arr, mode="RGBA")

    shards = [
        (450, 465, (255, 41, 120, 225), 0.00),
        (525, 475, (24, 224, 248, 220), 0.22),
        (625, 440, (255, 41, 120, 215), 0.48),
        (760, 420, (92, 235, 255, 210), 0.72),
        (840, 445, (0, 68, 229, 210), 0.86),
    ]

    n = len(clip_frames)
    out_frames: list[Image.Image] = []
    for i, mf in enumerate(clip_frames):
        t = i / float(n)
        canvas = base_bg.copy()

        m_rgba = mf.convert("RGBA")
        m_rgba.putalpha(feather_l)
        canvas.alpha_composite(m_rgba, (386, 0))

        # Breathing cyan aura around Makoto's Tarot card
        pulse = 0.28 + 0.72 * (0.5 + 0.5 * math.sin(2.0 * math.pi * t))
        tg = tarot_glow.copy()
        tg.putalpha(tg.getchannel("A").point(lambda v: int(v * pulse)))
        canvas.alpha_composite(tg, (492 - 68, 138 - 68))

        # Smooth rising P3R crystal shards
        fx = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(fx)
        for sx, sy0, col, po in shards:
            st = (t + po) % 1.0
            cy = sy0 - st * 185.0
            cx = sx + st * 18.0
            a = int(col[3] * math.sin(math.pi * st))
            d.polygon([(cx, cy), (cx + 12, cy - 13), (cx + 16, cy + 4)], fill=(col[0], col[1], col[2], a))
        canvas.alpha_composite(fx)

        # Crisp UI overlay (all 5 project cards + LIST header)
        canvas.alpha_composite(overlay)

        # Gliding cyan sheen on active '0 BlitzGate' white card
        _draw_diagonal_sheen(canvas, (30, 89, 424, 154), (t * 1.35) - 0.12, color=(24, 224, 248, 82), band_w=58)

        out_frames.append(canvas.convert("RGB"))

    _save_animated_webp(out_frames, OUT_DIR / "04_projects_social_link.webp", fps=20, quality=80)


# =============================================================================
# 6. CONFIG — 20 FPS ANIMATED WEBP (Makoto MP3 Glow + Dancing Equalizer)
# =============================================================================
def build_config_webp() -> None:
    w, h = 900, 476
    clip_frames = _load_webp_frames(SRC_DIR / "clip_config_makoto.webp")  # 50 frames @ 20fps
    overlay = Image.open(OV_DIR / "config_ui_overlay.png").convert("RGBA")
    feather_l = _make_horizontal_feather_mask(432, 384, "left", 84)
    mp3_glow = _make_radial_glow(64, (92, 235, 255), 165)

    particles = [
        (702, 350, (92, 235, 255, 220), 0.00),
        (740, 345, (24, 224, 248, 210), 0.30),
        (665, 315, (255, 41, 120, 210), 0.62),
        (782, 320, (92, 235, 255, 195), 0.80),
    ]

    n = len(clip_frames)
    out_frames: list[Image.Image] = []
    for i, mf in enumerate(clip_frames):
        t = i / float(n)
        canvas = Image.new("RGBA", (w, h), (14, 23, 59, 255))

        m_rgba = mf.convert("RGBA")
        m_rgba.putalpha(feather_l)
        canvas.alpha_composite(m_rgba, (468, 0))

        # Pulsing electric-cyan glow radiating from Makoto's MP3 player
        pulse = 0.30 + 0.70 * (0.5 + 0.5 * math.sin(2.0 * math.pi * t))
        mg = mp3_glow.copy()
        mg.putalpha(mg.getchannel("A").point(lambda v: int(v * pulse)))
        canvas.alpha_composite(mg, (712 - 64, 348 - 64))

        # Rising particles above MP3 player
        fx = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(fx)
        for px, py0, col, po in particles:
            pt = (t + po) % 1.0
            cy = py0 - pt * 165.0
            cx = px - pt * 12.0
            a = int(col[3] * math.sin(math.pi * pt))
            d.polygon([(cx, cy), (cx + 7, cy - 7), (cx + 9, cy + 4)], fill=(col[0], col[1], col[2], a))
        canvas.alpha_composite(fx)

        # Crisp Config UI overlay (ON/OFF toggles + contact pills + CONFIG white footer)
        canvas.alpha_composite(overlay)

        # Gliding cyan sheen on highlighted 'Cloud & DevOps Projects' bar (y: 124..161)
        _draw_diagonal_sheen(canvas, (0, 124, 504, 161), (t * 1.35) - 0.12, color=(24, 224, 248, 76), band_w=60)

        # Silky 20 FPS dancing 4-bar equalizer next to "♫ Color Your Night — Persona 3 Reload"
        eq_draw = ImageDraw.Draw(canvas)
        eq_specs = [
            (612, 3.0, 0.0, (0, 68, 229, 255)),
            (617, 4.0, 1.3, (230, 0, 29, 255)),
            (622, 2.0, 2.5, (24, 224, 248, 255)),
            (627, 3.0, 4.1, (0, 68, 229, 255)),
        ]
        for ex, freq, ph, col in eq_specs:
            bar_h = int(3 + 11 * (0.5 + 0.5 * math.sin(2.0 * math.pi * freq * t + ph)))
            eq_draw.rectangle([ex, 458 - bar_h, ex + 3, 458], fill=col)

        out_frames.append(canvas.convert("RGB"))

    _save_animated_webp(out_frames, OUT_DIR / "06_config_contact.webp", fps=20, quality=80)


# =============================================================================
# 3. SKILL MENU — PURE 60 FPS VECTOR SVG (Programming Languages)
# =============================================================================
def build_skill_languages(cfg: dict[str, Any]) -> str:
    w, h = 900, 396
    sk = cfg["skills_languages"]
    caustics_uri = embed_image("water_caustics_strip.png", 560, fmt="JPEG", quality=82)
    font_css = embed_font_css(["P3Display", "P3CondBold", "P3CondItalic", "P3SansBold", "P3SansSemi", "P3Mono"])

    tier_colors = {
        "CORE": (C_GOLD, C_INK),
        "ACTIVE": (C_CYAN_SOFT, C_INK),
        "INFRA": ("#7CE8FF", C_INK),
        "WEB": ("#9EB8FF", C_INK),
        "MOBILE": ("#A5D6FF", C_INK),
    }

    cards_svg: list[str] = []
    bar_clips: list[str] = []
    col_x = [108, 496]
    row_y = [104, 174, 244, 314]
    for idx, item in enumerate(sk["items"][:8]):
        col = idx % 2
        row = idx // 2
        cx = col_x[col]
        cy = row_y[row]
        is_primary = idx == 0
        name = escape(item["name"])
        tier = escape(item["tier"])
        note = escape(item["note"])
        lvl = max(10, min(100, int(item["level"])))
        t_bg, t_fg = tier_colors.get(tier, (C_CYAN_SOFT, C_INK))

        bar_x = 226
        bar_w = 130
        fill_w = round(bar_w * lvl / 100.0, 1)
        name_size = 20 if len(item["name"]) >= 11 else 23
        delay = f"{idx * 0.32:.2f}s"

        bar_clips.append(
            f'<clipPath id="skFill{idx}"><polygon points="{bar_x+4},12 {bar_x+fill_w+4:.1f},12 {bar_x+fill_w:.1f},22 {bar_x},22"/></clipPath>'
        )

        if is_primary:
            cards_svg.append(f"""
  <g transform="translate({cx}, {cy})">
    <polygon points="8,0 374,0 364,56 -2,56" fill="{C_WHITE}"/>
    <g clip-path="url(#skPrimaryClip)">
      <polygon points="-60,0 -10,0 -22,56 -72,56" fill="{C_CYAN}" fill-opacity="0.28" class="card-sheen"/>
    </g>
    <polygon points="374,0 382,0 372,56 364,56" fill="{C_RED}"/>
    <polygon points="10,4 16,4 8,52 2,52" fill="{C_BLUE}"/>
    <text x="26" y="26" font-family="P3Display" font-size="25" font-weight="800" font-style="italic" fill="{C_INK}">{name}</text>
    <polygon points="164,9 216,9 210,25 158,25" fill="{C_RED}"/>
    <text x="187" y="20.5" text-anchor="middle" font-family="P3Mono" font-size="9.5" font-weight="700" fill="{C_WHITE}">{tier}</text>
    <polygon points="{bar_x+4},12 {bar_x+bar_w+4},12 {bar_x+bar_w},22 {bar_x},22" fill="#D5DFF2"/>
    <polygon points="{bar_x+4},12 {bar_x+fill_w+4:.1f},12 {bar_x+fill_w:.1f},22 {bar_x},22" fill="{C_BLUE}"/>
    <g clip-path="url(#skFill{idx})">
      <polygon points="{bar_x-30},12 {bar_x-4},12 {bar_x-8},22 {bar_x-34},22" fill="{C_WHITE}" fill-opacity="0.72" class="bar-sweep" style="animation-delay:{delay}"/>
    </g>
    <text x="26" y="45" font-family="P3Mono" font-size="10" font-weight="700" fill="#2A4485">{note}</text>
  </g>""")
        else:
            cards_svg.append(f"""
  <g transform="translate({cx}, {cy})">
    <polygon points="8,0 374,0 364,56 -2,56" fill="{C_NAVY_DEEP}" fill-opacity="0.92" stroke="#1E46B8" stroke-width="1"/>
    <polygon points="8,0 14,0 4,56 -2,56" fill="{C_CYAN}"/>
    <text x="26" y="25" font-family="P3Display" font-size="{name_size}" font-weight="800" font-style="italic" fill="{C_WHITE}">{name}</text>
    <polygon points="164,9 216,9 210,25 158,25" fill="{t_bg}"/>
    <text x="187" y="20.5" text-anchor="middle" font-family="P3Mono" font-size="9.5" font-weight="700" fill="{t_fg}">{tier}</text>
    <polygon points="{bar_x+4},12 {bar_x+bar_w+4},12 {bar_x+bar_w},22 {bar_x},22" fill="#13255E"/>
    <polygon points="{bar_x+4},12 {bar_x+fill_w+4:.1f},12 {bar_x+fill_w:.1f},22 {bar_x},22" fill="url(#skBarGrad)"/>
    <g clip-path="url(#skFill{idx})">
      <polygon points="{bar_x-30},12 {bar_x-4},12 {bar_x-8},22 {bar_x-34},22" fill="{C_WHITE}" fill-opacity="0.75" class="bar-sweep" style="animation-delay:{delay}"/>
    </g>
    <text x="26" y="45" font-family="P3Mono" font-size="10" font-weight="700" fill="#8CD8FF">{note}</text>
  </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="SKILL — Programming Languages">
  <title>SKILL — Programming Languages</title>
  <style>
    {font_css}
    .sk-water {{ animation: skDrift 6.5s ease-in-out infinite alternate; }}
    @keyframes skDrift {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(-28px); }} }}
    .bar-sweep {{ animation: sweepX 2.8s ease-in-out infinite; }}
    @keyframes sweepX {{
      0%, 15% {{ transform: translateX(0px); opacity: 0; }}
      30% {{ opacity: 1; }}
      78% {{ transform: translateX(175px); opacity: 0.9; }}
      90%, 100% {{ transform: translateX(175px); opacity: 0; }}
    }}
    .card-sheen {{ animation: cSheen 3.6s ease-in-out infinite; }}
    @keyframes cSheen {{
      0%, 25% {{ transform: translateX(0px); opacity: 0; }}
      40% {{ opacity: 1; }}
      80% {{ transform: translateX(460px); opacity: 0.85; }}
      90%, 100% {{ transform: translateX(460px); opacity: 0; }}
    }}
    .gold-pulse {{ animation: gPulse 2.2s ease-in-out infinite alternate; }}
    @keyframes gPulse {{ 0% {{ opacity: 0.72; }} 100% {{ opacity: 1; }} }}
  </style>
  <defs>
    <linearGradient id="skBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#071B66"/>
      <stop offset="55%" stop-color="{C_NAVY}"/>
      <stop offset="100%" stop-color="#060F38"/>
    </linearGradient>
    <linearGradient id="skBarGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{C_BLUE}"/>
      <stop offset="100%" stop-color="{C_CYAN}"/>
    </linearGradient>
    <clipPath id="skTopStrip"><polygon points="440,0 900,0 900,92 396,92"/></clipPath>
    <clipPath id="skPrimaryClip"><polygon points="8,0 374,0 364,56 -2,56"/></clipPath>
    {''.join(bar_clips)}
  </defs>

  <rect x="0" y="0" width="{w}" height="{h}" fill="url(#skBg)"/>
  <g clip-path="url(#skTopStrip)" opacity="0.58">
    <g class="sk-water">
      <image href="{caustics_uri}" x="380" y="-12" width="580" height="165" preserveAspectRatio="xMidYMid slice"/>
    </g>
  </g>
  <polygon points="0,0 122,0 64,396 0,396" fill="{C_WHITE}"/>
  <polygon points="122,0 130,0 72,396 64,396" fill="{C_CYAN}"/>
  <g transform="translate(68, 372) rotate(-81.5)">
    <text x="0" y="0" font-family="P3Display" font-size="112" font-weight="800" font-style="italic" fill="#C7D0DF" letter-spacing="4">SKILL</text>
  </g>
  <text x="136" y="46" font-family="P3Display" font-size="38" font-weight="800" font-style="italic" fill="{C_WHITE}" letter-spacing="1.2">SKILL // PROGRAMMING LANGUAGES</text>
  <text x="136" y="68" font-family="P3SansSemi" font-size="13" font-weight="600" fill="{C_CYAN_SOFT}">{escape(sk['subtitle'])}</text>
  <g transform="translate(724, 16)">
    <text x="150" y="20" text-anchor="end" font-family="P3Display" font-size="22" font-weight="800" font-style="italic" fill="{C_WHITE}">PRIMARY</text>
    <polygon points="14,27 154,27 148,49 8,49" fill="{C_INK}"/>
    <text x="26" y="43" font-family="P3Display" font-size="18" font-weight="800" font-style="italic" fill="{C_GOLD}" class="gold-pulse">GO</text>
    <text x="64" y="42.5" font-family="P3Mono" font-size="11" font-weight="700" fill="{C_CYAN_SOFT}">+ 7 LANGS</text>
  </g>
  {''.join(cards_svg)}
</svg>
"""


# =============================================================================
# 5. SOCIAL STATS TRIANGLE — PURE 60 FPS VECTOR SVG (Live Telemetry)
# =============================================================================
def build_github_stats_triangle(cfg: dict[str, Any], stats: dict[str, Any], now_utc: dt.datetime) -> str:
    w, h = 900, 496
    p = cfg["profile"]
    caustics_uri = embed_image("water_caustics_strip.png", 520, fmt="JPEG", quality=82)
    font_css = embed_font_css(["P3Display", "P3CondBold", "P3CondItalic", "P3SansBold", "P3SansSemi", "P3Mono"])

    commits = int(stats["commits_year"])
    repos = int(stats["public_repos"])
    followers = int(stats["followers"])
    stars = int(stats["total_stars"])
    level = int(stats["level"])
    top_langs = stats.get("top_languages", [])[:6]
    synced = now_utc.strftime("%Y-%m-%d UTC")

    def stat_rings(cx: float, cy: float, r: float, core_fill: str, ring_stroke: str, spin_cls: str, delay: str) -> str:
        parts = [
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{core_fill}" fill-opacity="0.88"/>',
            f'<g transform="translate({cx}, {cy})"><circle cx="0" cy="0" r="{r}" fill="none" stroke="{C_CYAN_SOFT}" stroke-width="2" class="sonar-ring" style="animation-delay:{delay}"/></g>',
        ]
        for idx_r, (dr, op) in enumerate([(12, 0.58), (24, 0.45), (36, 0.34), (48, 0.24)]):
            dash = ' stroke-dasharray="48 18 14 16"' if idx_r in (1, 3) else ""
            rot_wrap_start = f'<g transform="translate({cx}, {cy})"><g class="{spin_cls}">' if dash else ""
            rot_wrap_end = "</g></g>" if dash else ""
            ccx, ccy = (0, 0) if dash else (cx, cy)
            parts.append(
                f'{rot_wrap_start}<circle cx="{ccx}" cy="{ccy}" r="{r + dr}" fill="none" stroke="{ring_stroke}" '
                f'stroke-width="2.2" stroke-opacity="{op}"{dash}/>{rot_wrap_end}'
            )
        return "\n    ".join(parts)

    lang_palette = [C_CYAN, "#389BFF", "#1C5BFF", "#7DE8FF", "#5F78FF", "#A8C6FF"]
    lang_bar_parts: list[str] = []
    lang_legend_parts: list[str] = []
    bx = 28.0
    total_bar_w = 340.0
    pct_sum = sum(max(1, int(l["pct"])) for l in top_langs) or 100
    for i, lang in enumerate(top_langs):
        seg_w = total_bar_w * max(1, int(lang["pct"])) / pct_sum
        col = lang_palette[i % len(lang_palette)]
        lang_bar_parts.append(
            f'<polygon points="{bx + 3:.1f},0 {bx + seg_w + 3:.1f},0 {bx + seg_w:.1f},8 {bx:.1f},8" fill="{col}"/>'
        )
        lx = 28 + (i % 3) * 116
        ly = 22 + (i // 3) * 16
        lang_legend_parts.append(
            f'<rect x="{lx}" y="{ly - 8}" width="8" height="8" fill="{col}"/>'
            f'<text x="{lx + 12}" y="{ly}" font-family="P3Mono" font-size="10" font-weight="700" fill="#D5E8FF">'
            f'{escape(lang["name"])} {lang["pct"]}%</text>'
        )
        bx += seg_w + 1.5

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GITHUB STATS — Persona 3 Reload Social Stats Triangle">
  <title>GITHUB STATS — @{escape(p['handle'])} Live Telemetry</title>
  <style>
    {font_css}
    .spin-cw {{ animation: rotCW 16s linear infinite; }}
    .spin-ccw {{ animation: rotCCW 20s linear infinite; }}
    @keyframes rotCW {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    @keyframes rotCCW {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
    .sonar-ring {{ animation: sonar 3.6s ease-out infinite; }}
    @keyframes sonar {{ 0% {{ transform: scale(1.0); opacity: 0.72; }} 100% {{ transform: scale(1.62); opacity: 0; }} }}
    .prism-breath {{ animation: pBreath 2.8s ease-in-out infinite alternate; }}
    @keyframes pBreath {{ 0% {{ opacity: 0.72; transform: scale(0.96); }} 100% {{ opacity: 1.0; transform: scale(1.05); }} }}
    .lang-scan {{ animation: lScan 3.4s ease-in-out infinite; }}
    @keyframes lScan {{
      0%, 15% {{ transform: translateX(0px); opacity: 0; }}
      30% {{ opacity: 0.9; }}
      80% {{ transform: translateX(380px); opacity: 0.85; }}
      95%, 100% {{ transform: translateX(380px); opacity: 0; }}
    }}
    .sync-dot {{ animation: sBlink 1.8s ease-in-out infinite; }}
    @keyframes sBlink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.2; }} }}
  </style>
  <defs>
    <clipPath id="stTopLeftClip"><polygon points="0,0 560,0 0,430"/></clipPath>
    <clipPath id="langBarClip"><rect x="28" y="0" width="352" height="8"/></clipPath>
    <linearGradient id="prismFill" x1="0.5" y1="0" x2="0.5" y2="1">
      <stop offset="0%" stop-color="{C_WHITE}" stop-opacity="0.92"/>
      <stop offset="55%" stop-color="{C_CYAN_SOFT}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{C_BLUE}" stop-opacity="0.36"/>
    </linearGradient>
    <radialGradient id="prismHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{C_CYAN_SOFT}" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="{C_CYAN}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="prismGrid" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(-14)">
      <path d="M 9 0 L 0 0 0 9" fill="none" stroke="{C_WHITE}" stroke-width="0.7" stroke-opacity="0.62"/>
    </pattern>
  </defs>

  <rect x="0" y="0" width="{w}" height="{h}" fill="{C_STATS_BG}"/>
  <g clip-path="url(#stTopLeftClip)">
    <image href="{caustics_uri}" x="0" y="0" width="560" height="320" preserveAspectRatio="xMidYMid slice" opacity="0.48"/>
    <rect x="0" y="0" width="560" height="430" fill="#0B1F54" fill-opacity="0.56"/>
    <polygon points="-20,165 420,64 460,210 -20,335" fill="#9AA5B8" fill-opacity="0.72"/>
    <polygon points="-20,130 435,28 446,66 -20,170" fill="{C_INK}" fill-opacity="0.92"/>
    <polygon points="-20,126 435,24 436,28 -20,130" fill="{C_RED}"/>
  </g>
  <polygon points="540,0 900,0 900,496 0,496 0,404" fill="{C_STATS_BG}"/>

  <g transform="translate(26, 62) rotate(-12.5)">
    <text x="64" y="6" font-family="P3Display" font-size="22" font-weight="800" font-style="italic" fill="#8292B2" letter-spacing="1">&lt; LB ··· RB &gt;</text>
    <text x="128" y="42" font-family="P3SansBold" font-size="16" font-weight="700" fill="{C_WHITE}">{escape(p['display_name'])}</text>
    <text x="128" y="66" font-family="P3Mono" font-size="11.5" font-weight="700" fill="{C_CYAN_SOFT}">@{escape(p['handle'])}</text>
    <text x="234" y="62" font-family="P3CondItalic" font-size="16" font-weight="700" font-style="italic" fill="#9EB0CF">LV</text>
    <text x="256" y="64" font-family="P3Display" font-size="30" font-weight="800" font-style="italic" fill="{C_WHITE}">{level}</text>
    <text x="88" y="102" font-family="P3Display" font-size="42" font-weight="800" font-style="italic" fill="{C_WHITE}" letter-spacing="0.8">GITHUB STATS</text>
    <polygon points="94,113 107,124 98,139 85,128" fill="{C_CYAN}"/>
    <text x="116" y="130" font-family="P3CondItalic" font-size="19" font-weight="700" font-style="italic" fill="{C_INK}">Backend &amp; Cloud</text>
  </g>

  <g>
    {stat_rings(574, 152, 74, '#63CAFF', '#4794F0', 'spin-cw', '0s')}
    {stat_rings(468, 304, 74, '#368CFF', '#3176E6', 'spin-ccw', '1.2s')}
    {stat_rings(662, 336, 74, '#184BE8', '#2A5BE0', 'spin-cw', '2.4s')}
  </g>

  <g transform="translate(562, 268)">
    <g class="prism-breath">
      <circle cx="0" cy="0" r="68" fill="url(#prismHalo)"/>
      <polygon points="7,-56 -58,16 52,42" fill="url(#prismFill)"/>
      <polygon points="7,-56 -58,16 52,42" fill="url(#prismGrid)"/>
      <polygon points="7,-56 -58,16 52,42" fill="none" stroke="{C_WHITE}" stroke-width="3.2"/>
      <polygon points="5,-55 -60,17 50,43" fill="none" stroke="{C_MAGENTA}" stroke-width="1.2" stroke-opacity="0.65"/>
    </g>
  </g>

  <g transform="translate(556, 150) rotate(-13)">
    <text x="0" y="12" font-family="P3Display" font-size="52" font-weight="800" font-style="italic" fill="{C_WHITE}" letter-spacing="-1">{commits}</text>
    <text x="74" y="4" font-family="P3CondItalic" font-size="30" font-weight="700" font-style="italic" fill="{C_WHITE}">Commits</text>
    <polygon points="44,18 228,18 224,41 40,41" fill="{C_INK}"/>
    <polygon points="40,18 68,18 64,41 36,41" fill="{C_BLUE}"/>
    <text x="52" y="34" text-anchor="middle" font-family="P3SansBold" font-size="13" fill="{C_CYAN_SOFT}">★</text>
    <text x="144" y="34" text-anchor="middle" font-family="P3SansSemi" font-size="12.5" font-weight="600" fill="{C_WHITE}">Last 12 Months</text>
  </g>

  <g transform="translate(302, 314) rotate(-13)">
    <text x="0" y="14" font-family="P3CondItalic" font-size="30" font-weight="700" font-style="italic" fill="{C_WHITE}">Repos</text>
    <text x="82" y="20" font-family="P3Display" font-size="56" font-weight="800" font-style="italic" fill="{C_WHITE}">{repos}</text>
    <polygon points="-2,34 186,34 182,57 -6,57" fill="{C_INK}"/>
    <polygon points="-6,34 22,34 18,57 -10,57" fill="{C_BLUE}"/>
    <text x="6" y="50" text-anchor="middle" font-family="P3SansBold" font-size="13" fill="{C_CYAN_SOFT}">◆</text>
    <text x="102" y="50" text-anchor="middle" font-family="P3SansSemi" font-size="12.5" font-weight="600" fill="{C_WHITE}">Public Builds</text>
  </g>

  <g transform="translate(612, 336) rotate(-13)">
    <text x="0" y="16" font-family="P3Display" font-size="54" font-weight="800" font-style="italic" fill="{C_WHITE}">{followers}</text>
    <text x="58" y="8" font-family="P3CondItalic" font-size="29" font-weight="700" font-style="italic" fill="{C_WHITE}">Network</text>
    <polygon points="32,26 226,26 222,49 28,49" fill="{C_INK}"/>
    <polygon points="28,26 56,26 52,49 24,49" fill="{C_BLUE}"/>
    <text x="40" y="42" text-anchor="middle" font-family="P3SansBold" font-size="13" fill="{C_GOLD}">★</text>
    <text x="138" y="42" text-anchor="middle" font-family="P3SansSemi" font-size="12.5" font-weight="600" fill="{C_WHITE}">Followers · ★ {stars} Stars</text>
  </g>

  <g transform="translate(0, 412)">
    <text x="28" y="-8" font-family="P3Mono" font-size="10.5" font-weight="700" fill="{C_CYAN_SOFT}" letter-spacing="1.2">TOP LANGUAGES // AUTO-SYNCED</text>
    {''.join(lang_bar_parts)}
    <g clip-path="url(#langBarClip)">
      <polygon points="0,0 32,0 26,8 -6,8" fill="{C_WHITE}" fill-opacity="0.72" class="lang-scan"/>
    </g>
    {''.join(lang_legend_parts)}
  </g>

  <circle cx="570" cy="474.5" r="3.2" fill="{C_CYAN}" class="sync-dot"/>
  <text x="876" y="478" text-anchor="end" font-family="P3Mono" font-size="10" font-weight="700" fill="#89A4D4">GITHUB ACTIONS TELEMETRY · SYNCED {synced}</text>
</svg>
"""


def build_command_button(prefix: str, label: str, width: int = 168, height: int = 38, active: bool = False) -> str:
    font_css = embed_font_css(["P3Display", "P3Mono"])
    p_esc = escape(prefix)
    l_esc = escape(label)
    if active:
        return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{p_esc} {l_esc}">
  <style>
    {font_css}
    .btn-sheen {{ animation: bGlide 3.2s ease-in-out infinite; }}
    @keyframes bGlide {{
      0%, 25% {{ transform: translateX(0px); opacity: 0; }}
      40% {{ opacity: 0.9; }}
      80% {{ transform: translateX({width + 60}px); opacity: 0.8; }}
      95%, 100% {{ transform: translateX({width + 60}px); opacity: 0; }}
    }}
  </style>
  <defs>
    <clipPath id="btnClip"><polygon points="10,4 {width-6},4 {width-13},{height-3} 4,{height-3}"/></clipPath>
  </defs>
  <polygon points="10,2 {width-2},2 {width-10},{height-2} 2,{height-2}" fill="{C_RED}"/>
  <polygon points="10,4 {width-6},4 {width-13},{height-3} 4,{height-3}" fill="{C_WHITE}"/>
  <g clip-path="url(#btnClip)">
    <polygon points="-34,4 -6,4 -14,{height-3} -42,{height-3}" fill="{C_CYAN}" fill-opacity="0.32" class="btn-sheen"/>
  </g>
  <polygon points="10,4 46,4 39,{height-3} 4,{height-3}" fill="{C_INK}"/>
  <text x="25" y="24" text-anchor="middle" font-family="P3Mono" font-size="11" font-weight="700" fill="{C_CYAN_SOFT}">{p_esc}</text>
  <text x="{(46 + width - 10)//2}" y="25.5" text-anchor="middle" font-family="P3Display" font-size="19" font-weight="800" font-style="italic" fill="{C_RED}" letter-spacing="0.8">{l_esc}</text>
</svg>
"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{p_esc} {l_esc}">
  <style>{font_css}</style>
  <polygon points="10,2 {width-2},2 {width-10},{height-2} 2,{height-2}" fill="{C_NAVY_DEEP}" stroke="{C_CYAN}" stroke-width="1.3"/>
  <polygon points="10,2 46,2 38,{height-2} 2,{height-2}" fill="{C_BLUE}"/>
  <text x="24" y="23.5" text-anchor="middle" font-family="P3Mono" font-size="11" font-weight="700" fill="{C_WHITE}">{p_esc}</text>
  <text x="{(46 + width - 10)//2}" y="25.5" text-anchor="middle" font-family="P3Display" font-size="18.5" font-weight="800" font-style="italic" fill="{C_CYAN_SOFT}" letter-spacing="0.8">{l_esc}</text>
</svg>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Persona 3 Reload 20 FPS WebP + 60 FPS SVG README assets")
    parser.add_argument("--fetch-github", action="store_true", help="Fetch live GitHub telemetry")
    parser.add_argument("--daily-only", action="store_true", help="Only rebuild live-date Hero WebP & GitHub Stats SVG")
    args = parser.parse_args()

    cfg = load_config()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    BTN_DIR.mkdir(parents=True, exist_ok=True)

    now_utc = dt.datetime.now(dt.timezone.utc)
    tz_offset = int(cfg["profile"].get("timezone_offset_hours", 7))
    now_local = now_utc + dt.timedelta(hours=tz_offset)
    phase, phase_label = compute_moon_phase(now_utc)

    stats = (
        fetch_github_stats(cfg["profile"]["handle"], cfg["stats_fallback"])
        if args.fetch_github
        else cfg["stats_fallback"]
    )

    # 1. Live Hero 20 FPS WebP (always rebuilt for fresh Date + Moon Phase HUD)
    build_hero_webp(now_local, phase, phase_label)

    # 2. Static-UI 20 FPS WebPs (Equip, Projects, Config)
    if not args.daily_only:
        build_equip_webp()
        build_projects_webp()
        build_config_webp()

    # 3. Pure 60 FPS Vector SVGs
    svg_outputs: dict[Path, str] = {
        OUT_DIR / "05_github_stats_triangle.svg": build_github_stats_triangle(cfg, stats, now_utc),
    }
    if not args.daily_only:
        svg_outputs[OUT_DIR / "03_skill_languages.svg"] = build_skill_languages(cfg)
        nav_prefixes = ["01", "02", "03", "04", "05"]
        for i, item in enumerate(cfg["hero_menu"][:5]):
            svg_outputs[BTN_DIR / f"nav_{item['id']}.svg"] = build_command_button(
                nav_prefixes[i], item["label"], width=172, height=38, active=bool(item.get("active"))
            )
        for idx, proj in enumerate(cfg["projects"][:5]):
            slug = re.sub(r"[^a-z0-9]+", "_", proj["name"].lower()).strip("_")
            short_lbl = proj["name"].replace("AWS Cloud VPC", "AWS VPC").upper()
            if len(short_lbl) > 11:
                short_lbl = short_lbl[:10]
            svg_outputs[BTN_DIR / f"proj_{idx}_{slug}.svg"] = build_command_button(
                proj["numeral"], f"{short_lbl} ↗", width=172, height=38, active=bool(proj.get("active"))
            )
        ch_prefixes = ["MAIL", "IN", "WEB", "GIT"]
        for idx, ch in enumerate(cfg["config_contact"]["channels"][:4]):
            slug = ch["short"].lower()
            svg_outputs[BTN_DIR / f"contact_{slug}.svg"] = build_command_button(
                ch_prefixes[idx], f"{ch['short']} ↗", width=214, height=40, active=(idx == 0)
            )

    for path, content in svg_outputs.items():
        ET.fromstring(content)
        path.write_text(content, encoding="utf-8")
        print(f"Built {path.relative_to(ROOT)} ({path.stat().st_size / 1024:.1f} KB)")

    print(
        f"Summary -> date={now_local.strftime('%Y-%m-%d %H:%M')} moon={phase_label} "
        f"commits={stats['commits_year']} repos={stats['public_repos']} followers={stats['followers']}"
    )


if __name__ == "__main__":
    main()
