#!/usr/bin/env python3
"""
Persona 3 Reload Authentic Animated Menu UI SVG Generator for GitHub Profile README.

- 0% AI-generated imagery: composites clean, deterministic cutouts extracted from
  the user's own Persona 3 Reload reference videos with hand-crafted SVG geometry,
  rich GPU-smooth CSS @keyframes motion, and subsetted OFL open-source fonts embedded
  directly inside each SVG (guaranteeing zero font fallback across GitHub & mobile).
- Live telemetry mode (--fetch-github): queries GitHub GraphQL/REST API to update
  the Social Stats Triangle and astronomical Moon Phase / Date HUD automatically.

Usage:
    python scripts/generate_p3r.py
    python scripts/generate_p3r.py --fetch-github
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

from fontTools import subset as ft_subset
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "profile.json"
FONTS_DIR = ROOT / "fonts"
SRC_DIR = ROOT / "assets" / "source"
OUT_DIR = ROOT / "assets"
BTN_DIR = OUT_DIR / "buttons"

# Persona 3 Reload Verified In-Game Color Tokens (sampled from HD reference frames)
C_CYAN = "#18E0F8"
C_CYAN_SOFT = "#5CEBFF"
C_AZURE = "#1BB8FF"
C_BLUE = "#0044E5"
C_COBALT = "#0B248A"
C_NAVY = "#09184D"
C_NAVY_DEEP = "#050C2B"
C_CONFIG_BG = "#0E173B"
C_STATS_BG = "#1E2333"
C_WHITE = "#FFFFFF"
C_INK = "#060B1E"
C_RED = "#E6001D"
C_MAGENTA = "#FF2978"
C_GOLD = "#F5D838"

# Font registry: CSS alias -> (ttf filename, weight, style)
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
_IMG_CACHE: dict[tuple[str, int, int, str, int, int], str] = {}


def load_config() -> dict[str, Any]:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def embed_font_css(aliases: list[str], extra_chars: str = "") -> str:
    """Subset each requested OFL TTF to printable ASCII + extra chars and return @font-face CSS."""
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


def embed_image(
    filename: str,
    max_w: int,
    max_h: int = 0,
    fmt: str = "JPEG",
    quality: int = 86,
    feather_left_px: int = 0,
) -> str:
    """Resize and base64-encode a clean extracted Drive asset (optional left alpha feather)."""
    key = (filename, max_w, max_h, fmt, quality, feather_left_px)
    if key in _IMG_CACHE:
        return _IMG_CACHE[key]
    img = Image.open(SRC_DIR / filename)
    if max_h > 0:
        img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    else:
        ratio = max_w / img.width
        if ratio < 1.0:
            img = img.resize((max_w, int(round(img.height * ratio))), Image.Resampling.LANCZOS)
    if feather_left_px > 0:
        img = img.convert("RGBA")
        alpha = img.getchannel("A")
        w_im, h_im = img.size
        feathered = Image.new("L", (w_im, h_im), 255)
        px = feathered.load()
        for x in range(min(feather_left_px, w_im)):
            val = int(round(255 * (x / float(feather_left_px))))
            for y in range(h_im):
                px[x, y] = val
        img.putalpha(Image.composite(alpha, feathered, feathered))
        fmt = "PNG"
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


def embed_raw_jpeg(filename: str) -> str:
    """Base64-encode a pre-built JPEG sprite sheet at exact native frame dimensions."""
    key = (filename, -1, -1, "RAW_JPEG", 0, 0)
    if key in _IMG_CACHE:
        return _IMG_CACHE[key]
    raw = (SRC_DIR / filename).read_bytes()
    uri = f"data:image/jpeg;base64,{base64.b64encode(raw).decode('ascii')}"
    _IMG_CACHE[key] = uri
    return uri
def compute_moon_phase(now_utc: dt.datetime) -> tuple[float, str]:
    """Return lunar cycle phase [0, 1) and Persona 3 style phase label."""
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


def moon_svg_glyph(cx: float, cy: float, r: float, phase: float) -> str:
    """Draw a crisp astronomical moon phase disc matching P3R's top-right HUD moon."""
    halo = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 5:.1f}" fill="{C_GOLD}" class="moon-halo"/>'
    dark_bg = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#14234E" stroke="{C_GOLD}" stroke-width="1.4"/>'
    if phase < 0.03 or phase > 0.97:
        return halo + dark_bg
    if 0.47 <= phase <= 0.53:
        return halo + f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{C_GOLD}"/>'

    angle = 2.0 * math.pi * phase
    rx = abs(math.cos(angle)) * r
    top_y = cy - r
    bot_y = cy + r
    if phase < 0.5:
        inner_sweep = 0 if phase < 0.25 else 1
        d = (
            f"M {cx:.2f} {top_y:.2f} "
            f"A {r:.2f} {r:.2f} 0 0 1 {cx:.2f} {bot_y:.2f} "
            f"A {rx:.2f} {r:.2f} 0 0 {inner_sweep} {cx:.2f} {top_y:.2f} Z"
        )
    else:
        inner_sweep = 0 if phase < 0.75 else 1
        d = (
            f"M {cx:.2f} {top_y:.2f} "
            f"A {r:.2f} {r:.2f} 0 0 0 {cx:.2f} {bot_y:.2f} "
            f"A {rx:.2f} {r:.2f} 0 0 {inner_sweep} {cx:.2f} {top_y:.2f} Z"
        )
    return halo + dark_bg + f'<path d="{d}" fill="{C_GOLD}"/>'


def fetch_github_stats(username: str, fallback: dict[str, Any]) -> dict[str, Any]:
    """Fetch live public stats via GitHub GraphQL (if token) or public REST/profile fallback."""
    stats = json.loads(json.dumps(fallback))
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    headers = {"User-Agent": "P3R-Profile-Builder/1.0"}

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
# 1. HERO BANNER — MAIN MENU UNDERWATER (Live Cycling P3R Menu + Water Motion)
# =============================================================================
def build_hero_main_menu(cfg: dict[str, Any], now_local: dt.datetime, phase: float, phase_label: str) -> str:
    w, h = 900, 506
    p = cfg["profile"]
    menu = cfg["hero_menu"]
    makoto_sprite_uri = embed_raw_jpeg("sprite_hero_makoto.jpg")
    caustics_uri = embed_image("water_caustics_strip.png", 560, fmt="JPEG", quality=84)
    hero_frames = 14
    hero_spr_w = 436
    hero_spr_h = h
    font_css = embed_font_css(
        ["P3Display", "P3CondBold", "P3CondItalic", "P3SansSemi", "P3SansBold", "P3Mono", "P3MonoMed"]
    )

    date_str = f"{now_local.month}/{now_local.day}"
    dow_str = now_local.strftime("%a").upper()
    hour = now_local.hour
    tod = "DARK HOUR" if hour == 0 else ("MORNING" if hour < 12 else ("AFTERNOON" if hour < 17 else "EVENING"))

    # Curved underwater vertical cascade of all 5 menu items (10s cycle, 2s each!)
    slots = [
        (428, 174, -9.0, 224),
        (450, 222, -5.5, 206),
        (442, 268, -2.0, 248),
        (454, 314, 1.8, 214),
        (438, 360, 5.5, 228),
    ]

    # Build synchronized 10s keyframes for 5 slots: item i active during [i*20%, (i+1)*20%]
    cycle_css_parts: list[str] = []
    for i in range(5):
        s = i * 20
        e = (i + 1) * 20
        if i == 0:
            # Active right at t=0 so instant first paint already showcases EQUIP red/white wedge!
            cycle_css_parts.append(f"""
    .slot-act-{i} {{ animation: act{i} 10s ease-out infinite; }}
    @keyframes act{i} {{
      0% {{ opacity: 1; transform: translateX(0px) scale(1); }}
      17.5% {{ opacity: 1; transform: translateX(0px) scale(1); }}
      19.5% {{ opacity: 0; transform: translateX(10px) scale(0.97); }}
      97.5% {{ opacity: 0; transform: translateX(-18px) scale(0.95); }}
      100% {{ opacity: 1; transform: translateX(0px) scale(1); }}
    }}
    .slot-idle-{i} {{ animation: idle{i} 10s linear infinite; }}
    @keyframes idle{i} {{
      0%, 18% {{ opacity: 0; }}
      20%, 98% {{ opacity: 1; }}
      100% {{ opacity: 0; }}
    }}""")
        elif i == 4:
            cycle_css_parts.append(f"""
    .slot-act-{i} {{ animation: act{i} 10s ease-out infinite; }}
    @keyframes act{i} {{
      0%, 78.5% {{ opacity: 0; transform: translateX(-18px) scale(0.95); }}
      80.8%, 97.5% {{ opacity: 1; transform: translateX(0px) scale(1); }}
      99.8%, 100% {{ opacity: 0; transform: translateX(10px) scale(0.97); }}
    }}
    .slot-idle-{i} {{ animation: idle{i} 10s linear infinite; }}
    @keyframes idle{i} {{
      0%, 79.5% {{ opacity: 1; }}
      80.5%, 98.5% {{ opacity: 0; }}
      99.5%, 100% {{ opacity: 1; }}
    }}""")
        else:
            cycle_css_parts.append(f"""
    .slot-act-{i} {{ animation: act{i} 10s ease-out infinite; }}
    @keyframes act{i} {{
      0%, {s - 1.5:.1f}% {{ opacity: 0; transform: translateX(-18px) scale(0.95); }}
      {s + 0.8:.1f}%, {e - 2.2:.1f}% {{ opacity: 1; transform: translateX(0px) scale(1); }}
      {e:.1f}%, 100% {{ opacity: 0; transform: translateX(10px) scale(0.97); }}
    }}
    .slot-idle-{i} {{ animation: idle{i} 10s linear infinite; }}
    @keyframes idle{i} {{
      0%, {s - 0.5:.1f}% {{ opacity: 1; }}
      {s + 0.5:.1f}%, {e - 1.0:.1f}% {{ opacity: 0; }}
      {e + 0.5:.1f}%, 100% {{ opacity: 1; }}
    }}""")

    menu_svg_parts: list[str] = []
    for idx, item in enumerate(menu[:5]):
        mx, my, ang, wedge_w = slots[idx]
        lbl = escape(item["label"].upper())
        sub_up = escape(item["sub"].upper())
        fill_c = C_CYAN_SOFT if idx % 2 == 1 else "#28C8FF"
        op = "0.96" if idx % 2 == 1 else "0.88"
        menu_svg_parts.append(f"""
    <g transform="translate({mx}, {my}) rotate({ang})">
      <!-- Idle cyan underwater menu state -->
      <g class="slot-idle-{idx}">
        <text x="2" y="3" font-family="P3Display" font-size="44" font-weight="800" font-style="italic" fill="#00165E" fill-opacity="0.48" letter-spacing="1">{lbl}</text>
        <text x="0" y="0" font-family="P3Display" font-size="44" font-weight="800" font-style="italic" fill="{fill_c}" fill-opacity="{op}" letter-spacing="1">{lbl}</text>
        <text x="{wedge_w - 22}" y="-9" font-family="P3Mono" font-size="10.5" font-weight="700" fill="#B6F4FF" fill-opacity="0.72" letter-spacing="1.2">// {sub_up}</text>
      </g>
      <!-- Active P3R White + Hot Magenta + Signal Red razor wedge state -->
      <g class="slot-act-{idx}">
        <polygon points="-24,-45 {wedge_w},-55 {wedge_w - 22},10 -18,12" fill="{C_MAGENTA}"/>
        <polygon points="-22,-41 {wedge_w - 6},-49 {wedge_w - 26},12 -16,14" fill="{C_WHITE}"/>
        <text x="5" y="4" font-family="P3Display" font-size="54" font-weight="800" font-style="italic" fill="{C_INK}" letter-spacing="1">{lbl}</text>
        <text x="9" y="-1" font-family="P3Display" font-size="54" font-weight="800" font-style="italic" fill="{C_RED}" letter-spacing="1">{lbl}</text>
        <polygon points="{wedge_w - 4},-34 {wedge_w + 132},-34 {wedge_w + 124},-14 {wedge_w - 12},-14" fill="{C_NAVY_DEEP}" fill-opacity="0.86"/>
        <text x="{wedge_w}" y="-20" font-family="P3Mono" font-size="10.5" font-weight="700" fill="{C_CYAN_SOFT}" letter-spacing="1.2">{sub_up}</text>
      </g>
    </g>""")

    moon_glyph = moon_svg_glyph(854, 42, 14.5, phase)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(p['display_name'])} — Persona 3 Reload Underwater Main Menu">
  <title>{escape(p['display_name'])} (@{escape(p['handle'])}) — {escape(p['role'])}</title>
  <style>
    {font_css}
    .caustic-ray-a {{ animation: rayA 5.5s ease-in-out infinite alternate; }}
    .caustic-ray-b {{ animation: rayB 7.0s ease-in-out infinite alternate; }}
    @keyframes rayA {{
      0% {{ opacity: 0.20; transform: translateX(0px); }}
      100% {{ opacity: 0.46; transform: translateX(-34px); }}
    }}
    @keyframes rayB {{
      0% {{ opacity: 0.14; transform: translateX(-20px); }}
      100% {{ opacity: 0.38; transform: translateX(26px); }}
    }}
    .ripple-band {{ animation: ripSlide 6.0s ease-in-out infinite alternate; }}
    @keyframes ripSlide {{
      0% {{ transform: translateX(-24px) scaleY(0.92); opacity: 0.26; }}
      100% {{ transform: translateX(24px) scaleY(1.08); opacity: 0.52; }}
    }}
    .bub-a {{ animation: riseA 4.8s linear infinite; }}
    .bub-b {{ animation: riseB 6.2s linear 1.1s infinite; }}
    .bub-c {{ animation: riseA 5.4s linear 2.4s infinite; }}
    .bub-d {{ animation: riseB 4.2s linear 3.1s infinite; }}
    .bub-e {{ animation: riseA 6.8s linear 0.6s infinite; }}
    @keyframes riseA {{
      0% {{ transform: translate(0px, 50px); opacity: 0; }}
      15% {{ opacity: 0.78; }}
      80% {{ opacity: 0.55; }}
      100% {{ transform: translate(12px, -130px); opacity: 0; }}
    }}
    @keyframes riseB {{
      0% {{ transform: translate(0px, 60px); opacity: 0; }}
      18% {{ opacity: 0.68; }}
      82% {{ opacity: 0.48; }}
      100% {{ transform: translate(-14px, -155px); opacity: 0; }}
    }}
    .moon-halo {{ animation: mHalo 2.6s ease-in-out infinite alternate; }}
    @keyframes mHalo {{
      0% {{ opacity: 0.15; }}
      100% {{ opacity: 0.48; }}
    }}
    .live-dot {{ animation: dotBlink 1.8s ease-in-out infinite; }}
    @keyframes dotBlink {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.25; }}
    }}
    .hero-makoto-play {{ animation: heroMakoto 2.4s steps({hero_frames - 1}, end) infinite alternate; }}
    @keyframes heroMakoto {{
      from {{ transform: translateY(0px); }}
      to {{ transform: translateY(-{(hero_frames - 1) * hero_spr_h}px); }}
    }}
    .hero-caustic-drift {{ animation: hcDrift 6.5s ease-in-out infinite alternate; }}
    @keyframes hcDrift {{
      0% {{ transform: translateX(0px); }}
      100% {{ transform: translateX(-28px); }}
    }}
    {''.join(cycle_css_parts)}
  </style>
  <defs>
    <linearGradient id="heroOceanBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#2CEEFF"/>
      <stop offset="16%" stop-color="#10A7FD"/>
      <stop offset="38%" stop-color="#066CD2"/>
      <stop offset="68%" stop-color="#0034BA"/>
      <stop offset="100%" stop-color="#0000AF"/>
    </linearGradient>
    <linearGradient id="heroFeatherGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="88%" stop-color="#FFFFFF"/>
      <stop offset="100%" stop-color="#000000"/>
    </linearGradient>
    <mask id="heroRightFeather">
      <rect x="0" y="0" width="{hero_spr_w}" height="{h}" fill="url(#heroFeatherGrad)"/>
    </mask>
    <clipPath id="heroMakotoClip">
      <rect x="0" y="0" width="{hero_spr_w}" height="{h}"/>
    </clipPath>
    <linearGradient id="causticFadeV" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="62%" stop-color="#FFFFFF"/>
      <stop offset="100%" stop-color="#000000"/>
    </linearGradient>
    <mask id="heroCausticMask">
      <rect x="370" y="0" width="530" height="240" fill="url(#causticFadeV)"/>
    </mask>
    <linearGradient id="heroRay" x1="0.7" y1="0" x2="0.25" y2="1">
      <stop offset="0%" stop-color="{C_CYAN}" stop-opacity="0.72"/>
      <stop offset="55%" stop-color="{C_AZURE}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{C_BLUE}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="heroBotScrim" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#020D47" stop-opacity="0"/>
      <stop offset="100%" stop-color="#020B3D" stop-opacity="0.82"/>
    </linearGradient>
  </defs>

  <!-- Seamless Color Your Night deep-water gradient backdrop -->
  <rect x="0" y="0" width="{w}" height="{h}" fill="url(#heroOceanBg)"/>

  <!-- Real underwater caustics texture drifting across top-right -->
  <g mask="url(#heroCausticMask)" opacity="0.92">
    <g class="hero-caustic-drift">
      <image href="{caustics_uri}" x="360" y="0" width="590" height="250" preserveAspectRatio="xMidYMin slice"/>
    </g>
  </g>

  <!-- LIVE ANIMATED MAKOTO SPRITE (14 real frames from Drive Color_Your_Night.mp4!) -->
  <g mask="url(#heroRightFeather)">
    <g clip-path="url(#heroMakotoClip)">
      <g class="hero-makoto-play">
        <image href="{makoto_sprite_uri}" x="0" y="0" width="{hero_spr_w}" height="{hero_frames * hero_spr_h}" preserveAspectRatio="none"/>
      </g>
    </g>
  </g>

  <!-- Animated underwater caustic surface ribbons & sunlit shafts -->
  <g class="ripple-band">
    <ellipse cx="565" cy="24" rx="130" ry="14" fill="{C_CYAN_SOFT}" fill-opacity="0.55"/>
    <ellipse cx="730" cy="48" rx="115" ry="12" fill="{C_WHITE}" fill-opacity="0.40"/>
    <ellipse cx="635" cy="76" rx="95" ry="9" fill="{C_CYAN}" fill-opacity="0.42"/>
  </g>
  <g class="caustic-ray-a">
    <polygon points="520,0 618,0 455,506 365,506" fill="url(#heroRay)"/>
    <polygon points="735,0 812,0 680,506 602,506" fill="url(#heroRay)"/>
  </g>
  <g class="caustic-ray-b">
    <polygon points="640,0 715,0 568,506 492,506" fill="url(#heroRay)"/>
  </g>

  <!-- Crisp animated rising underwater bubbles & shards -->
  <g>
    <circle cx="382" cy="430" r="6" fill="none" stroke="{C_CYAN_SOFT}" stroke-width="1.6" class="bub-a"/>
    <circle cx="408" cy="470" r="3.2" fill="{C_WHITE}" class="bub-b"/>
    <circle cx="468" cy="465" r="4.5" fill="none" stroke="{C_WHITE}" stroke-width="1.3" class="bub-c"/>
    <circle cx="678" cy="440" r="5.5" fill="none" stroke="{C_CYAN_SOFT}" stroke-width="1.5" class="bub-d"/>
    <circle cx="745" cy="410" r="3.5" fill="{C_CYAN_SOFT}" class="bub-e"/>
    <circle cx="812" cy="390" r="6.5" fill="none" stroke="{C_CYAN_SOFT}" stroke-width="1.5" class="bub-b"/>
    <circle cx="848" cy="340" r="3" fill="{C_WHITE}" class="bub-a"/>
    <polygon points="365,365 374,358 378,370" fill="{C_MAGENTA}" fill-opacity="0.82" class="bub-c"/>
    <polygon points="790,360 801,353 798,367" fill="{C_CYAN_SOFT}" fill-opacity="0.75" class="bub-d"/>
  </g>

  <!-- Bottom right contrast scrim for sharp legibility -->
  <rect x="330" y="382" width="570" height="124" fill="url(#heroBotScrim)"/>

  <!-- Left cropped vertical watermark (exact motif from main_clean.png) -->
  <g transform="translate(36, 488) rotate(-90)" opacity="0.92">
    <text x="0" y="0" font-family="P3Display" font-size="64" font-weight="800" font-style="italic" fill="{C_INK}" letter-spacing="4">MAIN</text>
    <text x="155" y="0" font-family="P3Display" font-size="64" font-weight="800" font-style="italic" fill="#7D8799" letter-spacing="2">01</text>
  </g>

  <!-- Top-Left Minimalist White Wallet-style Profile Tag -->
  <g transform="translate(22, 18)">
    <rect x="0" y="0" width="202" height="54" fill="{C_WHITE}" fill-opacity="0.96" stroke="{C_INK}" stroke-width="1.5"/>
    <rect x="0" y="0" width="5" height="54" fill="{C_BLUE}"/>
    <text x="14" y="27" font-family="P3SansBold" font-size="20" font-weight="700" fill="{C_INK}" letter-spacing="0.5">@{escape(p['handle'])}</text>
    <circle cx="18" cy="40.5" r="3.2" fill="{C_RED}" class="live-dot"/>
    <text x="27" y="44" font-family="P3MonoMed" font-size="10.5" font-weight="500" fill="#2A3A63">{escape(p['location'])} · live</text>
  </g>

  <!-- Top-Right Live Date & Astronomical Moon Phase HUD -->
  <g>
    <polygon points="642,14 886,14 876,68 628,68" fill="{C_NAVY_DEEP}" fill-opacity="0.86"/>
    <polygon points="635,14 642,14 628,68 621,68" fill="{C_CYAN}"/>
    <text x="652" y="45" font-family="P3Display" font-size="30" font-weight="800" font-style="italic" fill="{C_WHITE}">{date_str}</text>
    <rect x="720" y="24" width="38" height="17" fill="{C_WHITE}"/>
    <text x="739" y="36.5" text-anchor="middle" font-family="P3CondBold" font-size="12" font-weight="700" fill="{C_NAVY_DEEP}">{dow_str}</text>
    <text x="765" y="38" font-family="P3CondItalic" font-size="14" font-weight="700" font-style="italic" fill="{C_CYAN_SOFT}">{tod}</text>
    <text x="720" y="57" font-family="P3Mono" font-size="9.5" font-weight="700" fill="{C_GOLD}" letter-spacing="1">{phase_label}</text>
    {moon_glyph}
  </g>

  <!-- Live Cycling P3R Underwater Command Menu Stack -->
  {''.join(menu_svg_parts)}

  <!-- Bottom-Right Engineer Identity Plate -->
  <g>
    <text x="876" y="432" text-anchor="end" font-family="P3Display" font-size="34" font-weight="800" font-style="italic" fill="{C_WHITE}" letter-spacing="1.5">{escape(p['display_name'])}</text>
    <line x1="560" y1="444" x2="876" y2="444" stroke="{C_CYAN_SOFT}" stroke-width="1.5" stroke-opacity="0.85"/>
    <rect x="560" y="437" width="128" height="14" fill="#002399"/>
    <text x="564" y="447.5" font-family="P3Mono" font-size="10" font-weight="700" fill="{C_CYAN_SOFT}" letter-spacing="1">CLASS // ROLE</text>
    <text x="876" y="467" text-anchor="end" font-family="P3SansBold" font-size="16" font-weight="700" fill="{C_WHITE}" letter-spacing="0.4">{escape(p['role'])}</text>
    <text x="876" y="486" text-anchor="end" font-family="P3MonoMed" font-size="10.5" font-weight="500" fill="#A8ECFF">{escape(p['tagline'])}</text>
  </g>
</svg>
"""


# =============================================================================
# 2. EQUIP MENU — TECH STACK LOADOUT (Floating Makoto + Sheen + Pulsing LB/RB)
# =============================================================================
def _equip_icon(kind: str, active: bool) -> str:
    stroke = C_WHITE if active else C_CYAN_SOFT
    bg = C_BLUE if active else "#0D2D96"
    glyphs = {
        "api": f'<path d="M12,13 L7,17 L12,21 M22,13 L27,17 L22,21 M19,11 L15,23" fill="none" stroke="{stroke}" stroke-width="2" stroke-linecap="square"/>',
        "cloud": f'<path d="M10,22 H24 A4,4 0 0 0 24,14 A5.5,5.5 0 0 0 13.5,12.5 A4.5,4.5 0 0 0 10,22 Z" fill="none" stroke="{stroke}" stroke-width="1.9"/>',
        "db": f'<ellipse cx="17" cy="12" rx="7" ry="2.6" fill="none" stroke="{stroke}" stroke-width="1.8"/><path d="M10,12 V21 C10,22.5 24,22.5 24,21 V12 M10,16.5 C10,18 24,18 24,16.5" fill="none" stroke="{stroke}" stroke-width="1.8"/>',
        "queue": f'<path d="M7,14 H22 M19,11 L23,14 L19,17 M27,20 H12 M15,17 L11,20 L15,23" fill="none" stroke="{stroke}" stroke-width="1.9"/>',
        "ops": f'<polygon points="17,10 24,14 24,20 17,24 10,20 10,14" fill="none" stroke="{stroke}" stroke-width="1.8"/><circle cx="17" cy="17" r="2.2" fill="{stroke}"/>',
    }
    return f"""
      <polygon points="4,4 38,4 32,30 -2,30" fill="{bg}"/>
      <g transform="translate(1,0)">{glyphs.get(kind, glyphs['api'])}</g>"""


def build_equip_stack(cfg: dict[str, Any]) -> str:
    w, h = 900, 496
    eq = cfg["equip_stack"]
    makoto_sprite_uri = embed_raw_jpeg("sprite_equip_makoto.jpg")
    eq_frames = 12
    # Full-height seamless right panel matching sprite aspect 370x428 -> 428x496 (starts cleanly at x=472!)
    eq_spr_x, eq_spr_y, eq_spr_w, eq_spr_h = 472, 0, 428, h
    eq_navy = "#0B1E5A"
    font_css = embed_font_css(["P3Display", "P3CondBold", "P3CondItalic", "P3SansBold", "P3SansSemi", "P3SansBoldIt", "P3Mono"])

    rows_svg: list[str] = []
    y_start = 94
    row_gap = 62
    for idx, slot in enumerate(eq["slots"][:5]):
        ry = y_start + idx * row_gap
        active = bool(slot.get("active"))
        cat = escape(slot["category"])
        title = escape(slot["title"])
        secondary = escape(slot["secondary"])
        s_lbl = escape(slot["spec_label"])
        s_val = escape(slot["spec_value"])
        icon = _equip_icon(slot.get("icon", "api"), active)

        if active:
            rows_svg.append(f"""
  <g transform="translate(0, {ry})">
    <polygon points="22,-16 146,-16 140,-1 16,-1" fill="#04103A"/>
    <text x="26" y="-5" font-family="P3CondItalic" font-size="12" font-weight="700" font-style="italic" fill="{C_CYAN_SOFT}" letter-spacing="0.8">{cat}</text>
    <!-- Stark white active bar with animated cyan/white sweep sheen -->
    <polygon points="0,0 532,0 520,42 0,42" fill="{C_WHITE}"/>
    <g clip-path="url(#eqActiveClip)">
      <polygon points="-80,0 -18,0 -36,42 -98,42" fill="{C_CYAN}" fill-opacity="0.32" class="eq-sheen"/>
    </g>
    <polygon points="532,0 540,0 528,42 520,42" fill="{C_RED}"/>
    <g transform="translate(30, 4)">{icon}</g>
    <text x="82" y="21" font-family="P3SansBold" font-size="15" font-weight="700" fill="{C_INK}">{title}</text>
    <text x="82" y="36" font-family="P3Mono" font-size="10" font-weight="700" fill="#2A4485">{secondary}</text>
    <text x="436" y="27" text-anchor="end" font-family="P3CondItalic" font-size="13" font-weight="700" font-style="italic" fill="#1C3473">{s_lbl} ·</text>
    <text x="510" y="28" text-anchor="end" font-family="P3Display" font-size="21" font-weight="800" font-style="italic" fill="{C_INK}">{s_val}</text>
  </g>""")
        else:
            delay = f"{idx * 0.45:.2f}s"
            rows_svg.append(f"""
  <g transform="translate(0, {ry})">
    <text x="28" y="-3" font-family="P3CondItalic" font-size="12" font-weight="700" font-style="italic" fill="#6390D9" letter-spacing="0.7">{cat}</text>
    <g transform="translate(30, 3)">
      <g class="icon-pulse" style="animation-delay:{delay}">{icon}</g>
    </g>
    <text x="82" y="20" font-family="P3SansBold" font-size="14.5" font-weight="700" fill="{C_CYAN_SOFT}">{title}</text>
    <text x="82" y="36" font-family="P3Mono" font-size="10" font-weight="700" fill="#77B8F5">{secondary}</text>
    <text x="416" y="24" text-anchor="end" font-family="P3CondItalic" font-size="12.5" font-weight="700" font-style="italic" fill="#50A8E8">{s_lbl} ·</text>
    <text x="490" y="25" text-anchor="end" font-family="P3Display" font-size="19" font-weight="800" font-style="italic" fill="{C_CYAN}">{s_val}</text>
  </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="EQUIP — Tech Stack Loadout">
  <title>EQUIP — Backend &amp; Cloud Tech Stack</title>
  <style>
    {font_css}
    .eq-makoto-play {{ animation: eqMakoto 2.1s steps({eq_frames - 1}, end) infinite alternate; }}
    @keyframes eqMakoto {{
      from {{ transform: translateY(0px); }}
      to {{ transform: translateY(-{(eq_frames - 1) * eq_spr_h}px); }}
    }}
    .shard-drift {{ animation: sFloat 3.6s ease-in-out infinite alternate; }}
    @keyframes sFloat {{
      0% {{ transform: translateY(0px); }}
      100% {{ transform: translateY(-10px); }}
    }}
    .water-shimmer {{ animation: wShift 6s ease-in-out infinite alternate; }}
    @keyframes wShift {{
      0% {{ transform: translateX(0px); opacity: 0.9; }}
      100% {{ transform: translateX(-22px); opacity: 1; }}
    }}
    .eq-sheen {{ animation: sheenMove 3.4s ease-in-out infinite; }}
    @keyframes sheenMove {{
      0%, 20% {{ transform: translateX(0px); opacity: 0; }}
      35% {{ opacity: 1; }}
      75% {{ transform: translateX(690px); opacity: 0.9; }}
      85%, 100% {{ transform: translateX(690px); opacity: 0; }}
    }}
    .lb-nudge {{ animation: nudgeL 1.6s ease-in-out infinite alternate; }}
    .rb-nudge {{ animation: nudgeR 1.6s ease-in-out infinite alternate; }}
    @keyframes nudgeL {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(-5px); }} }}
    @keyframes nudgeR {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(5px); }} }}
    .icon-pulse {{ animation: icGlow 3.2s ease-in-out infinite; }}
    @keyframes icGlow {{
      0%, 100% {{ opacity: 0.85; }}
      50% {{ opacity: 1; }}
    }}
    .eq-part1 {{ animation: pRise 5.2s linear infinite; }}
    .eq-part2 {{ animation: pRise 6.4s linear 1.8s infinite; }}
    @keyframes pRise {{
      0% {{ transform: translateY(24px); opacity: 0; }}
      20% {{ opacity: 0.85; }}
      85% {{ opacity: 0.6; }}
      100% {{ transform: translateY(-110px); opacity: 0; }}
    }}
  </style>
  <defs>
    <clipPath id="eqActiveClip">
      <polygon points="0,0 532,0 520,42 0,42"/>
    </clipPath>
    <clipPath id="eqMakotoClip">
      <rect x="{eq_spr_x}" y="{eq_spr_y}" width="{eq_spr_w}" height="{eq_spr_h}"/>
    </clipPath>
  </defs>

  <!-- Main deep navy background matched pixel-exact to sprite_equip_makoto.jpg (#0B1E5A) -->
  <rect x="0" y="0" width="{w}" height="{h}" fill="{eq_navy}"/>

  <!-- Giant subtle EQUIP watermark behind lower-left dark panel -->
  <text x="16" y="476" font-family="P3Display" font-size="146" font-weight="800" font-style="italic" fill="#102975" letter-spacing="4">EQUIP</text>

  <!-- FULL-HEIGHT SEAMLESS ANIMATED RIGHT PANEL (real water caustics + white diagonal + animated Makoto!) -->
  <g clip-path="url(#eqMakotoClip)">
    <g class="eq-makoto-play">
      <image href="{makoto_sprite_uri}" x="{eq_spr_x}" y="{eq_spr_y}" width="{eq_spr_w}" height="{eq_frames * eq_spr_h}" preserveAspectRatio="none"/>
    </g>
  </g>

  <!-- Rising P3R water/crystal particles near the white diagonal -->
  <polygon points="690,260 702,250 706,265" fill="{C_CYAN}" class="eq-part1"/>
  <polygon points="785,235 796,227 794,242" fill="{C_MAGENTA}" class="eq-part2"/>
  <circle cx="725" cy="295" r="4" fill="none" stroke="{C_CYAN_SOFT}" stroke-width="1.5" class="eq-part2"/>

  <!-- Top Header Strip (< LB  Tech Stack  RB >) -->
  <polygon points="0,0 536,0 512,66 0,66" fill="{C_WHITE}"/>
  <polygon points="0,0 536,0 526,26 0,26" fill="{C_NAVY_DEEP}"/>
  <polygon points="0,0 132,0 114,66 0,66" fill="{C_INK}"/>
  <text x="18" y="47" font-family="P3Display" font-size="34" font-weight="800" font-style="italic" fill="{C_WHITE}" letter-spacing="1.5" transform="rotate(-8 56 40)">EQUIP</text>

  <!-- Animated LB / RB authentic P3R bumper indicators -->
  <g class="lb-nudge">
    <text x="148" y="24" font-family="P3Display" font-size="19" font-weight="800" font-style="italic" fill="{C_RED}">&lt;</text>
  </g>
  <text x="164" y="24" font-family="P3Display" font-size="22" font-weight="800" font-style="italic" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="0.8">LB</text>
  <text x="444" y="24" font-family="P3Display" font-size="22" font-weight="800" font-style="italic" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="0.8">RB</text>
  <g class="rb-nudge">
    <text x="476" y="24" font-family="P3Display" font-size="19" font-weight="800" font-style="italic" fill="{C_RED}">&gt;</text>
  </g>

  <text x="164" y="54" font-family="P3SansBold" font-size="18" font-weight="700" fill="{C_INK}" letter-spacing="0.4">Tech Stack &amp; Infrastructure Loadout</text>

  <!-- 5 Equip Stack Rows (rendered cleanly OVER the dark navy left portion of the full-height canvas!) -->
  {''.join(rows_svg)}

  <!-- Bottom-Left Effect & Info Box -->
  <g transform="translate(30, 412)">
    <rect x="0" y="0" width="66" height="20" rx="10" fill="{C_CYAN_SOFT}"/>
    <text x="33" y="14" text-anchor="middle" font-family="P3SansBold" font-size="12" font-weight="700" fill="{C_INK}">Effect</text>
    <text x="78" y="15" font-family="P3SansBold" font-size="14" font-weight="700" fill="{C_CYAN_SOFT}">+{escape(eq['effect_badge'])}</text>

    <rect x="26" y="29" width="40" height="15" rx="7.5" fill="none" stroke="{C_CYAN_SOFT}" stroke-width="1.2"/>
    <text x="46" y="40" text-anchor="middle" font-family="P3Mono" font-size="9.5" font-weight="700" fill="{C_CYAN_SOFT}">Info</text>
    <text x="78" y="41" font-family="P3SansSemi" font-size="12.5" font-weight="600" fill="{C_WHITE}" fill-opacity="0.92">{escape(eq['info_line_1'])}</text>
    <text x="78" y="59" font-family="P3SansSemi" font-size="12.5" font-weight="600" fill="{C_WHITE}" fill-opacity="0.92">{escape(eq['info_line_2'])}</text>
  </g>

  <!-- Bottom-right crisp P3R prompt bar with dark contrast ribbon -->
  <polygon points="622,446 900,446 900,496 604,496" fill="{C_NAVY_DEEP}" fill-opacity="0.92"/>
  <polygon points="616,446 622,446 604,496 598,496" fill="{C_CYAN}"/>
  <line x1="630" y1="471" x2="884" y2="471" stroke="{C_WHITE}" stroke-width="1.1" stroke-opacity="0.75"/>
  <text x="880" y="465" text-anchor="end" font-family="P3SansBoldIt" font-size="13" font-weight="700" font-style="italic" fill="{C_WHITE}">Core Backend &amp; Cloud Loadout</text>
  <text x="880" y="486" text-anchor="end" font-family="P3Mono" font-size="10" font-weight="700" fill="{C_CYAN_SOFT}">01 // EQUIP · PRODUCTION STACK</text>
</svg>
"""


# =============================================================================
# 3. SKILL MENU — PROGRAMMING LANGUAGES (Animated Energy Bars + Caustics)
# =============================================================================
def build_skill_languages(cfg: dict[str, Any]) -> str:
    w, h = 900, 396
    sk = cfg["skills_languages"]
    caustics_uri = embed_image("water_caustics_strip.png", 600, fmt="JPEG", quality=84)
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
    <!-- P3R slanted proficiency bar with animated energy sweep -->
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
    <!-- P3R slanted proficiency bar with animated energy sweep -->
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
    @keyframes skDrift {{
      0% {{ transform: translateX(0px); }}
      100% {{ transform: translateX(-28px); }}
    }}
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
    @keyframes gPulse {{
      0% {{ opacity: 0.72; }}
      100% {{ opacity: 1; }}
    }}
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
    <clipPath id="skTopStrip">
      <polygon points="440,0 900,0 900,92 396,92"/>
    </clipPath>
    <clipPath id="skPrimaryClip">
      <polygon points="8,0 374,0 364,56 -2,56"/>
    </clipPath>
    {''.join(bar_clips)}
  </defs>

  <!-- Main deep cobalt-navy canvas -->
  <rect x="0" y="0" width="{w}" height="{h}" fill="url(#skBg)"/>

  <!-- Drifting real underwater caustics ribbon at top-right -->
  <g clip-path="url(#skTopStrip)" opacity="0.58">
    <g class="sk-water">
      <image href="{caustics_uri}" x="380" y="-12" width="580" height="165" preserveAspectRatio="xMidYMid slice"/>
    </g>
  </g>

  <!-- Iconic white diagonal left edge + giant vertical SKILL watermark -->
  <polygon points="0,0 122,0 64,396 0,396" fill="{C_WHITE}"/>
  <polygon points="122,0 130,0 72,396 64,396" fill="{C_CYAN}"/>
  <g transform="translate(68, 372) rotate(-81.5)">
    <text x="0" y="0" font-family="P3Display" font-size="112" font-weight="800" font-style="italic" fill="#C7D0DF" letter-spacing="4">SKILL</text>
  </g>

  <!-- Header Title & COST-style Language Summary Badge -->
  <text x="136" y="46" font-family="P3Display" font-size="38" font-weight="800" font-style="italic" fill="{C_WHITE}" letter-spacing="1.2">SKILL // PROGRAMMING LANGUAGES</text>
  <text x="136" y="68" font-family="P3SansSemi" font-size="13" font-weight="600" fill="{C_CYAN_SOFT}">{escape(sk['subtitle'])}</text>

  <!-- Top-Right COST-style Badge -->
  <g transform="translate(724, 16)">
    <text x="150" y="20" text-anchor="end" font-family="P3Display" font-size="22" font-weight="800" font-style="italic" fill="{C_WHITE}">PRIMARY</text>
    <polygon points="14,27 154,27 148,49 8,49" fill="{C_INK}"/>
    <text x="26" y="43" font-family="P3Display" font-size="18" font-weight="800" font-style="italic" fill="{C_GOLD}" class="gold-pulse">GO</text>
    <text x="64" y="42.5" font-family="P3Mono" font-size="11" font-weight="700" fill="{C_CYAN_SOFT}">+ 7 LANGS</text>
  </g>

  <!-- 8 Language Skill Cards -->
  {''.join(cards_svg)}
</svg>
"""


# =============================================================================
# 4. SOCIAL LINK LIST — FEATURED PROJECTS (Tarot Aura + Rising Shards + Sheen)
# =============================================================================
def build_projects_social_link(cfg: dict[str, Any]) -> str:
    w, h = 900, 506
    projects = cfg["projects"]
    makoto_sprite_uri = embed_raw_jpeg("sprite_slink_makoto.jpg")
    sl_frames = 10
    sl_spr_x, sl_spr_w, sl_spr_h = 386, 514, h
    font_css = embed_font_css(["P3Display", "P3CondBold", "P3CondItalic", "P3SansBold", "P3SansSemi", "P3Mono"])

    cards_svg: list[str] = []
    y_start = 86
    row_h = 80
    for idx, proj in enumerate(projects[:5]):
        ry = y_start + idx * row_h
        x_shift = idx * 6
        active = bool(proj.get("active"))
        num = escape(proj["numeral"])
        name = escape(proj["name"])
        blbl = escape(proj["badge_label"])
        bval = escape(proj["badge_value"])
        stack = escape(proj["stack"])
        delay = f"{idx * 0.55:.2f}s"

        if active:
            cards_svg.append(f"""
  <g transform="translate({24 + x_shift}, {ry})">
    <polygon points="4,0 404,0 416,69 14,69" fill="{C_RED}"/>
    <polygon points="0,3 397,3 408,69 10,69" fill="{C_WHITE}"/>
    <g clip-path="url(#slActClip)">
      <polygon points="-70,3 -14,3 -26,69 -82,69" fill="{C_CYAN}" fill-opacity="0.34" class="sl-sheen"/>
    </g>
    <g transform="translate(10, 6) rotate(-7)">
      <rect x="0" y="0" width="30" height="39" fill="{C_INK}" stroke="{C_WHITE}" stroke-width="2"/>
      <text x="15" y="28" text-anchor="middle" font-family="P3Display" font-size="24" font-weight="800" font-style="italic" fill="{C_WHITE}">{num}</text>
    </g>
    <text x="50" y="33" font-family="P3Display" font-size="28" font-weight="800" font-style="italic" fill="{C_INK}" letter-spacing="0.4">{name}</text>
    <text x="318" y="30" text-anchor="end" font-family="P3CondBold" font-size="11.5" font-weight="700" fill="#4B5675" letter-spacing="1">{blbl}</text>
    <text x="394" y="34" text-anchor="end" font-family="P3Display" font-size="25" font-weight="800" font-style="italic" fill="{C_INK}">{bval}</text>
    <polygon points="16,41 394,41 400,63 21,63" fill="{C_INK}"/>
    <text x="208" y="55.5" text-anchor="middle" font-family="P3Mono" font-size="9.3" font-weight="700" fill="{C_WHITE}">{stack}</text>
  </g>""")
        else:
            cards_svg.append(f"""
  <g transform="translate({24 + x_shift}, {ry})">
    <polygon points="0,0 396,0 408,68 12,68" fill="#081A52" fill-opacity="0.96"/>
    <!-- Subtle travelling cyan edge pulse across stacked project cards -->
    <polygon points="392,0 396,0 408,68 404,68" fill="{C_CYAN}" class="card-edge-pulse" style="animation-delay:{delay}"/>
    <g transform="translate(10, 5) rotate(-7)">
      <rect x="0" y="0" width="30" height="38" fill="#04123D" stroke="{C_CYAN_SOFT}" stroke-width="1.8"/>
      <text x="15" y="27" text-anchor="middle" font-family="P3Display" font-size="21" font-weight="800" font-style="italic" fill="{C_CYAN_SOFT}">{num}</text>
    </g>
    <text x="50" y="32" font-family="P3Display" font-size="26" font-weight="800" font-style="italic" fill="{C_CYAN_SOFT}" letter-spacing="0.4">{name}</text>
    <text x="320" y="29" text-anchor="end" font-family="P3CondBold" font-size="11" font-weight="700" fill="#6BB8FF" letter-spacing="1">{blbl}</text>
    <text x="392" y="33" text-anchor="end" font-family="P3Display" font-size="24" font-weight="800" font-style="italic" fill="{C_CYAN_SOFT}">{bval}</text>
    <polygon points="16,40 392,40 398,61 21,61" fill="{C_CYAN_SOFT}"/>
    <text x="207" y="54" text-anchor="middle" font-family="P3Mono" font-size="9.3" font-weight="700" fill="{C_INK}">{stack}</text>
  </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="LIST — Featured Projects">
  <title>LIST — Featured Backend &amp; Cloud Projects</title>
  <style>
    {font_css}
    .sl-makoto-play {{ animation: slMakoto 1.8s steps({sl_frames - 1}, end) infinite alternate; }}
    @keyframes slMakoto {{
      from {{ transform: translateY(0px); }}
      to {{ transform: translateY(-{(sl_frames - 1) * sl_spr_h}px); }}
    }}
    .tarot-aura {{ animation: tPulse 2.6s ease-in-out infinite alternate; }}
    @keyframes tPulse {{
      0% {{ opacity: 0.16; transform: scale(0.92); }}
      100% {{ opacity: 0.62; transform: scale(1.12); }}
    }}
    .sl-sheen {{ animation: slGlide 3.4s ease-in-out infinite; }}
    @keyframes slGlide {{
      0%, 22% {{ transform: translateX(0px); opacity: 0; }}
      36% {{ opacity: 1; }}
      78% {{ transform: translateX(490px); opacity: 0.9; }}
      90%, 100% {{ transform: translateX(490px); opacity: 0; }}
    }}
    .shard-up-1 {{ animation: sUp 4.4s linear infinite; }}
    .shard-up-2 {{ animation: sUp 5.6s linear 1.2s infinite; }}
    .shard-up-3 {{ animation: sUp 4.9s linear 2.5s infinite; }}
    .shard-up-4 {{ animation: sUp 6.0s linear 0.6s infinite; }}
    @keyframes sUp {{
      0% {{ transform: translate(0px, 50px); opacity: 0; }}
      18% {{ opacity: 0.92; }}
      82% {{ opacity: 0.72; }}
      100% {{ transform: translate(16px, -160px); opacity: 0; }}
    }}
    .rail-thumb {{ animation: railSlide 5s ease-in-out infinite alternate; }}
    @keyframes railSlide {{
      0% {{ transform: translate(0px, 0px); }}
      100% {{ transform: translate(12px, 210px); }}
    }}
    .card-edge-pulse {{ animation: ePulse 2.8s ease-in-out infinite; }}
    @keyframes ePulse {{
      0%, 100% {{ opacity: 0.15; }}
      50% {{ opacity: 0.95; }}
    }}
  </style>
  <defs>
    <linearGradient id="slWaterBg" x1="0" y1="0" x2="0.1" y2="1">
      <stop offset="0%" stop-color="#2CE2FF"/>
      <stop offset="30%" stop-color="#089BFF"/>
      <stop offset="100%" stop-color="#0026B8"/>
    </linearGradient>
    <radialGradient id="tarotGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{C_CYAN_SOFT}" stop-opacity="0.95"/>
      <stop offset="45%" stop-color="{C_BLUE}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{C_BLUE}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="slActClip">
      <polygon points="0,3 397,3 408,69 10,69"/>
    </clipPath>
    <clipPath id="slMakotoClip">
      <rect x="{sl_spr_x}" y="0" width="{sl_spr_w}" height="{sl_spr_h}"/>
    </clipPath>
    <linearGradient id="slLeftFeatherGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#000000"/>
      <stop offset="12%" stop-color="#FFFFFF"/>
      <stop offset="100%" stop-color="#FFFFFF"/>
    </linearGradient>
    <mask id="slLeftFeather">
      <rect x="{sl_spr_x}" y="0" width="{sl_spr_w}" height="{sl_spr_h}" fill="url(#slLeftFeatherGrad)"/>
    </mask>
  </defs>

  <!-- Underwater cyan-to-cobalt left base -->
  <rect x="0" y="0" width="{w}" height="{h}" fill="url(#slWaterBg)"/>

  <!-- LIVE ANIMATED MAKOTO SOCIAL LINK SPRITE (10 real frames from Drive Menus.mp4!) -->
  <g mask="url(#slLeftFeather)">
    <g clip-path="url(#slMakotoClip)">
      <g class="sl-makoto-play">
        <image href="{makoto_sprite_uri}" x="{sl_spr_x}" y="0" width="{sl_spr_w}" height="{sl_frames * sl_spr_h}" preserveAspectRatio="none"/>
      </g>
    </g>
  </g>

  <!-- Breathing cyan aura directly around the Tarot card in Makoto's hand -->
  <g transform="translate(492, 138)">
    <circle cx="0" cy="0" r="68" fill="url(#tarotGlow)" class="tarot-aura"/>
  </g>

  <!-- Rising P3R magenta & electric cyan crystal shards -->
  <polygon points="445,440 457,426 462,444" fill="{C_MAGENTA}" class="shard-up-1"/>
  <polygon points="518,460 532,448 527,466" fill="{C_CYAN}" class="shard-up-2"/>
  <polygon points="622,420 634,406 638,426" fill="{C_MAGENTA}" class="shard-up-3"/>
  <polygon points="755,390 768,376 774,394" fill="{C_CYAN_SOFT}" class="shard-up-4"/>
  <polygon points="842,415 854,402 858,420" fill="{C_BLUE}" class="shard-up-2"/>
  <polygon points="468,280 478,270 482,284" fill="{C_WHITE}" class="shard-up-4"/>

  <!-- Top-Left LIST Header -->
  <text x="24" y="60" font-family="P3Display" font-size="48" font-weight="800" font-style="italic" fill="{C_WHITE}" letter-spacing="1">LIST</text>
  <polygon points="130,26 346,26 336,52 120,52" fill="{C_NAVY_DEEP}" fill-opacity="0.88"/>
  <polygon points="120,26 126,26 116,52 110,52" fill="{C_RED}"/>
  <text x="138" y="43.5" font-family="P3Mono" font-size="11.5" font-weight="700" fill="{C_CYAN_SOFT}" letter-spacing="1.2">FEATURED PROJECTS</text>

  <!-- Animated left diagonal scroll rail -->
  <line x1="12" y1="100" x2="32" y2="480" stroke="{C_INK}" stroke-width="5"/>
  <line x1="12" y1="100" x2="18" y2="205" stroke="{C_WHITE}" stroke-width="5" class="rail-thumb"/>

  <!-- 5 Stacked Social Link Project Cards -->
  {''.join(cards_svg)}

  <!-- Bottom-right crisp P3R prompt with dark contrast ribbon -->
  <polygon points="592,445 900,445 900,506 572,506" fill="{C_NAVY_DEEP}" fill-opacity="0.92"/>
  <polygon points="586,445 592,445 572,506 566,506" fill="{C_CYAN}"/>
  <line x1="600" y1="474" x2="882" y2="474" stroke="{C_WHITE}" stroke-width="1.2" stroke-opacity="0.82"/>
  <text x="878" y="467" text-anchor="end" font-family="P3CondItalic" font-size="15" font-weight="700" font-style="italic" fill="{C_WHITE}">Select a project button below to open repo</text>
  <text x="878" y="492" text-anchor="end" font-family="P3Mono" font-size="10.2" font-weight="700" fill="{C_CYAN_SOFT}">00 BlitzGate · 500 VUs · 0% Oversell</text>
</svg>
"""


# =============================================================================
# 5. SOCIAL STATS TRIANGLE — GITHUB TELEMETRY (Rotating Rings + Prism Pulse)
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
            # Expanding sonar ripple ring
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
    @keyframes sonar {{
      0% {{ transform: scale(1.0); opacity: 0.72; }}
      100% {{ transform: scale(1.62); opacity: 0; }}
    }}
    .prism-breath {{ animation: pBreath 2.8s ease-in-out infinite alternate; }}
    @keyframes pBreath {{
      0% {{ opacity: 0.72; transform: scale(0.96); }}
      100% {{ opacity: 1.0; transform: scale(1.05); }}
    }}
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
    <clipPath id="stTopLeftClip">
      <polygon points="0,0 560,0 0,430"/>
    </clipPath>
    <clipPath id="langBarClip">
      <rect x="28" y="0" width="352" height="8"/>
    </clipPath>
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

  <!-- Main diagonal charcoal-navy field -->
  <rect x="0" y="0" width="{w}" height="{h}" fill="{C_STATS_BG}"/>

  <!-- Top-Left faded underwater sky wedge -->
  <g clip-path="url(#stTopLeftClip)">
    <image href="{caustics_uri}" x="0" y="0" width="560" height="320" preserveAspectRatio="xMidYMid slice" opacity="0.48"/>
    <rect x="0" y="0" width="560" height="430" fill="#0B1F54" fill-opacity="0.56"/>
    <polygon points="-20,165 420,64 460,210 -20,335" fill="#9AA5B8" fill-opacity="0.72"/>
    <polygon points="-20,130 435,28 446,66 -20,170" fill="{C_INK}" fill-opacity="0.92"/>
    <polygon points="-20,126 435,24 436,28 -20,130" fill="{C_RED}"/>
  </g>

  <polygon points="540,0 900,0 900,496 0,496 0,404" fill="{C_STATS_BG}"/>

  <!-- Top-Left Tilted Header Group -->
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

  <!-- ICONIC 3 INTERSECTING ROTATING & PULSING CONCENTRIC CIRCLES -->
  <g>
    {stat_rings(574, 152, 74, '#63CAFF', '#4794F0', 'spin-cw', '0s')}
    {stat_rings(468, 304, 74, '#368CFF', '#3176E6', 'spin-ccw', '1.2s')}
    {stat_rings(662, 336, 74, '#184BE8', '#2A5BE0', 'spin-cw', '2.4s')}
  </g>

  <!-- CENTRAL BREATHING PRISM TRIANGLE -->
  <g transform="translate(562, 268)">
    <g class="prism-breath">
      <circle cx="0" cy="0" r="68" fill="url(#prismHalo)"/>
      <polygon points="7,-56 -58,16 52,42" fill="url(#prismFill)"/>
      <polygon points="7,-56 -58,16 52,42" fill="url(#prismGrid)"/>
      <polygon points="7,-56 -58,16 52,42" fill="none" stroke="{C_WHITE}" stroke-width="3.2"/>
      <polygon points="5,-55 -60,17 50,43" fill="none" stroke="{C_MAGENTA}" stroke-width="1.2" stroke-opacity="0.65"/>
    </g>
  </g>

  <!-- METRIC 1: COMMITS -->
  <g transform="translate(556, 150) rotate(-13)">
    <text x="0" y="12" font-family="P3Display" font-size="52" font-weight="800" font-style="italic" fill="{C_WHITE}" letter-spacing="-1">{commits}</text>
    <text x="74" y="4" font-family="P3CondItalic" font-size="30" font-weight="700" font-style="italic" fill="{C_WHITE}">Commits</text>
    <polygon points="44,18 228,18 224,41 40,41" fill="{C_INK}"/>
    <polygon points="40,18 68,18 64,41 36,41" fill="{C_BLUE}"/>
    <text x="52" y="34" text-anchor="middle" font-family="P3SansBold" font-size="13" fill="{C_CYAN_SOFT}">★</text>
    <text x="144" y="34" text-anchor="middle" font-family="P3SansSemi" font-size="12.5" font-weight="600" fill="{C_WHITE}">Last 12 Months</text>
  </g>

  <!-- METRIC 2: REPOS -->
  <g transform="translate(302, 314) rotate(-13)">
    <text x="0" y="14" font-family="P3CondItalic" font-size="30" font-weight="700" font-style="italic" fill="{C_WHITE}">Repos</text>
    <text x="82" y="20" font-family="P3Display" font-size="56" font-weight="800" font-style="italic" fill="{C_WHITE}">{repos}</text>
    <polygon points="-2,34 186,34 182,57 -6,57" fill="{C_INK}"/>
    <polygon points="-6,34 22,34 18,57 -10,57" fill="{C_BLUE}"/>
    <text x="6" y="50" text-anchor="middle" font-family="P3SansBold" font-size="13" fill="{C_CYAN_SOFT}">◆</text>
    <text x="102" y="50" text-anchor="middle" font-family="P3SansSemi" font-size="12.5" font-weight="600" fill="{C_WHITE}">Public Builds</text>
  </g>

  <!-- METRIC 3: NETWORK & STARS -->
  <g transform="translate(612, 336) rotate(-13)">
    <text x="0" y="16" font-family="P3Display" font-size="54" font-weight="800" font-style="italic" fill="{C_WHITE}">{followers}</text>
    <text x="58" y="8" font-family="P3CondItalic" font-size="29" font-weight="700" font-style="italic" fill="{C_WHITE}">Network</text>
    <polygon points="32,26 226,26 222,49 28,49" fill="{C_INK}"/>
    <polygon points="28,26 56,26 52,49 24,49" fill="{C_BLUE}"/>
    <text x="40" y="42" text-anchor="middle" font-family="P3SansBold" font-size="13" fill="{C_GOLD}">★</text>
    <text x="138" y="42" text-anchor="middle" font-family="P3SansSemi" font-size="12.5" font-weight="600" fill="{C_WHITE}">Followers · ★ {stars} Stars</text>
  </g>

  <!-- Bottom-Left Top Languages Auto-Telemetry Strip with animated scanline -->
  <g transform="translate(0, 412)">
    <text x="28" y="-8" font-family="P3Mono" font-size="10.5" font-weight="700" fill="{C_CYAN_SOFT}" letter-spacing="1.2">TOP LANGUAGES // AUTO-SYNCED</text>
    {''.join(lang_bar_parts)}
    <g clip-path="url(#langBarClip)">
      <polygon points="0,0 32,0 26,8 -6,8" fill="{C_WHITE}" fill-opacity="0.72" class="lang-scan"/>
    </g>
    {''.join(lang_legend_parts)}
  </g>

  <!-- Bottom-Right Live Sync Stamp -->
  <circle cx="570" cy="474.5" r="3.2" fill="{C_CYAN}" class="sync-dot"/>
  <text x="876" y="478" text-anchor="end" font-family="P3Mono" font-size="10" font-weight="700" fill="#89A4D4">GITHUB ACTIONS TELEMETRY · SYNCED {synced}</text>
</svg>
"""


# =============================================================================
# 6. CONFIG MENU — AVAILABILITY & CONTACT (MP3 Aura + Equalizer + Sheen)
# =============================================================================
def build_config_contact(cfg: dict[str, Any]) -> str:
    w, h = 900, 476
    cc = cfg["config_contact"]
    p = cfg["profile"]
    makoto_sprite_uri = embed_raw_jpeg("sprite_config_makoto.jpg")
    cfg_frames = 12
    cfg_spr_x, cfg_spr_y, cfg_spr_w, cfg_spr_h = 468, 2, 432, 392
    font_css = embed_font_css(["P3Display", "P3CondBold", "P3CondItalic", "P3SansBold", "P3SansSemi", "P3SansBoldIt", "P3Mono"])

    rows_svg: list[str] = []

    ty_start = 82
    for i, tog in enumerate(cc["toggles"][:3]):
        ry = ty_start + i * 44
        lbl = escape(tog["label"])
        is_on = bool(tog.get("on", True))
        hi = bool(tog.get("highlight", False))

        if hi:
            rows_svg.append(f"""
  <g transform="translate(0, {ry})">
    <path d="M 0,-5 L 502,-5 Q 510,-5 510,3 L 510,27 Q 510,35 502,35 L 0,35 Z" fill="{C_RED}"/>
    <path d="M 0,-2 L 499,-2 Q 507,-2 507,5 L 507,28 Q 507,35 499,35 L 0,35 Z" fill="{C_WHITE}"/>
    <g clip-path="url(#cfgHiClip)">
      <polygon points="-70,-2 -12,-2 -24,35 -82,35" fill="{C_CYAN}" fill-opacity="0.30" class="cfg-sheen"/>
    </g>
    <text x="278" y="22" text-anchor="end" font-family="P3SansBold" font-size="15.5" font-weight="700" fill="{C_INK}">{lbl}</text>
    <rect x="296" y="4" width="186" height="24" rx="12" fill="{C_INK}"/>
    <rect x="{298 if is_on else 390}" y="6" width="90" height="20" rx="10" fill="{C_WHITE}"/>
    <text x="343" y="20.5" text-anchor="middle" font-family="P3SansBoldIt" font-size="13" font-weight="700" font-style="italic" fill="{C_INK if is_on else '#69779B'}">ON</text>
    <text x="435" y="20.5" text-anchor="middle" font-family="P3SansBoldIt" font-size="13" font-weight="700" font-style="italic" fill="{'#69779B' if is_on else C_INK}">OFF</text>
  </g>""")
        else:
            rows_svg.append(f"""
  <g transform="translate(0, {ry})">
    <text x="278" y="21" text-anchor="end" font-family="P3SansBold" font-size="15.5" font-weight="700" fill="{C_CYAN_SOFT}">{lbl}</text>
    <rect x="296" y="3" width="186" height="24" rx="12" fill="#070D26"/>
    <rect x="{298 if is_on else 390}" y="5" width="90" height="20" rx="10" fill="{C_WHITE}"/>
    <text x="343" y="19.5" text-anchor="middle" font-family="P3SansBoldIt" font-size="13" font-weight="700" font-style="italic" fill="{C_INK if is_on else '#53628A'}">ON</text>
    <text x="435" y="19.5" text-anchor="middle" font-family="P3SansBoldIt" font-size="13" font-weight="700" font-style="italic" fill="{'#53628A' if is_on else C_INK}">OFF</text>
  </g>""")

    cy_start = 228
    for i, ch in enumerate(cc["channels"][:4]):
        ry = cy_start + i * 40
        lbl = escape(ch["label"])
        val = escape(ch["value"])
        rows_svg.append(f"""
  <g transform="translate(0, {ry})">
    <text x="150" y="20" text-anchor="end" font-family="P3SansBold" font-size="15" font-weight="700" fill="{C_CYAN_SOFT}">{lbl}</text>
    <rect x="168" y="2" width="314" height="26" rx="13" fill="#070D26" stroke="#1E3473" stroke-width="1"/>
    <text x="325" y="19.5" text-anchor="middle" font-family="P3Mono" font-size="11.5" font-weight="700" fill="{C_WHITE}">{val}</text>
  </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="CONFIG — Contact &amp; System Availability">
  <title>CONFIG — Availability &amp; Contact Channels</title>
  <style>
    {font_css}
    .cfg-makoto-play {{ animation: cfgMakoto 2.0s steps({cfg_frames - 1}, end) infinite alternate; }}
    @keyframes cfgMakoto {{
      from {{ transform: translateY(0px); }}
      to {{ transform: translateY(-{(cfg_frames - 1) * cfg_spr_h}px); }}
    }}
    .mp3-aura {{ animation: mp3Pulse 2.4s ease-in-out infinite alternate; }}
    @keyframes mp3Pulse {{
      0% {{ opacity: 0.25; transform: scale(0.88); }}
      100% {{ opacity: 0.82; transform: scale(1.18); }}
    }}
    .cfg-sheen {{ animation: cfgGlide 3.4s ease-in-out infinite; }}
    @keyframes cfgGlide {{
      0%, 22% {{ transform: translateX(0px); opacity: 0; }}
      36% {{ opacity: 1; }}
      78% {{ transform: translateX(580px); opacity: 0.9; }}
      90%, 100% {{ transform: translateX(580px); opacity: 0; }}
    }}
    .cfg-part1 {{ animation: cRise 4.6s linear infinite; }}
    .cfg-part2 {{ animation: cRise 5.8s linear 1.6s infinite; }}
    .cfg-part3 {{ animation: cRise 5.0s linear 3.0s infinite; }}
    @keyframes cRise {{
      0% {{ transform: translate(0px, 24px); opacity: 0; }}
      20% {{ opacity: 0.9; }}
      82% {{ opacity: 0.65; }}
      100% {{ transform: translate(-10px, -155px); opacity: 0; }}
    }}
    .eq-b1 {{ animation: eq1 0.72s ease-in-out infinite alternate; }}
    .eq-b2 {{ animation: eq2 0.56s ease-in-out infinite alternate; }}
    .eq-b3 {{ animation: eq3 0.84s ease-in-out infinite alternate; }}
    .eq-b4 {{ animation: eq2 0.64s ease-in-out 0.18s infinite alternate; }}
    @keyframes eq1 {{ from {{ transform: scaleY(0.28); }} to {{ transform: scaleY(1.0); }} }}
    @keyframes eq2 {{ from {{ transform: scaleY(0.20); }} to {{ transform: scaleY(0.95); }} }}
    @keyframes eq3 {{ from {{ transform: scaleY(0.42); }} to {{ transform: scaleY(1.0); }} }}
    .cfg-thumb {{ animation: cThumb 4.5s ease-in-out infinite alternate; }}
    @keyframes cThumb {{ 0% {{ transform: translateY(0px); }} 100% {{ transform: translateY(120px); }} }}
  </style>
  <defs>
    <linearGradient id="cfgFade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{C_CONFIG_BG}" stop-opacity="1"/>
      <stop offset="28%" stop-color="{C_CONFIG_BG}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="mp3Glow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{C_CYAN_SOFT}" stop-opacity="0.95"/>
      <stop offset="45%" stop-color="{C_CYAN}" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="{C_BLUE}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="cfgMakotoClip">
      <rect x="{cfg_spr_x}" y="0" width="{cfg_spr_w}" height="384"/>
    </clipPath>
    <linearGradient id="cfgLeftFeatherGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#000000"/>
      <stop offset="22%" stop-color="#FFFFFF"/>
      <stop offset="100%" stop-color="#FFFFFF"/>
    </linearGradient>
    <mask id="cfgLeftFeather">
      <rect x="{cfg_spr_x}" y="{cfg_spr_y}" width="{cfg_spr_w}" height="{cfg_spr_h}" fill="url(#cfgLeftFeatherGrad)"/>
    </mask>
    <clipPath id="cfgHiClip">
      <path d="M 0,-2 L 499,-2 Q 507,-2 507,5 L 507,28 Q 507,35 499,35 L 0,35 Z"/>
    </clipPath>
  </defs>

  <!-- Midnight navy background matching config_clean.png -->
  <rect x="0" y="0" width="{w}" height="{h}" fill="{C_CONFIG_BG}"/>

  <!-- LIVE ANIMATED MAKOTO CONFIG SPRITE (12 real frames from Drive Menus.mp4!) -->
  <g mask="url(#cfgLeftFeather)">
    <g clip-path="url(#cfgMakotoClip)">
      <g class="cfg-makoto-play">
        <image href="{makoto_sprite_uri}" x="{cfg_spr_x}" y="{cfg_spr_y}" width="{cfg_spr_w}" height="{cfg_frames * cfg_spr_h}" preserveAspectRatio="none"/>
      </g>
    </g>
  </g>
  <!-- Pulsing electric-cyan glow & rising particles over Makoto's glowing MP3 player -->
  <g clip-path="url(#cfgMakotoClip)">
    <g transform="translate(712, 355)">
      <circle cx="0" cy="0" r="64" fill="url(#mp3Glow)" class="mp3-aura"/>
    </g>
    <rect x="702" y="340" width="5" height="5" fill="{C_CYAN_SOFT}" class="cfg-part1"/>
    <polygon points="736,335 744,327 746,338" fill="{C_CYAN}" class="cfg-part2"/>
    <polygon points="660,290 668,282 670,294" fill="{C_MAGENTA}" class="cfg-part3"/>
    <circle cx="775" cy="310" r="3.5" fill="none" stroke="{C_CYAN_SOFT}" stroke-width="1.4" class="cfg-part1"/>
  </g>

  <!-- Top-left [Info] pill + banner text -->
  <rect x="64" y="24" width="38" height="16" rx="8" fill="none" stroke="{C_CYAN_SOFT}" stroke-width="1.3"/>
  <text x="83" y="35.5" text-anchor="middle" font-family="P3Mono" font-size="9.5" font-weight="700" fill="{C_CYAN_SOFT}">Info</text>
  <text x="112" y="36.5" font-family="P3SansSemi" font-size="13.5" font-weight="600" fill="{C_CYAN_SOFT}">{escape(cc['info_banner'])}</text>

  <!-- Animated left vertical scrollbar track -->
  <rect x="30" y="182" width="5" height="168" fill="{C_INK}"/>
  <rect x="30" y="182" width="5" height="24" fill="{C_WHITE}" class="cfg-thumb"/>

  <!-- Availability Toggles + Contact Channels -->
  {''.join(rows_svg)}

  <!-- Bottom Crisp White Footer Band + Giant Cropped CONFIG Watermark -->
  <rect x="0" y="384" width="{w}" height="92" fill="{C_WHITE}"/>
  <text x="6" y="472" font-family="P3Display" font-size="112" font-weight="800" font-style="italic" fill="#C4CCD8" letter-spacing="3">CONFIG</text>

  <!-- Right-aligned signature + Live Animated Audio Equalizer for Color Your Night -->
  <line x1="560" y1="438" x2="880" y2="438" stroke="{C_NAVY}" stroke-width="1.2" stroke-opacity="0.35"/>
  <text x="880" y="430" text-anchor="end" font-family="P3SansBoldIt" font-size="13.5" font-weight="700" font-style="italic" fill="{C_INK}">Select a channel below to connect</text>

  <!-- 4 live animated equalizer bars anchored at bottom y=458 -->
  <g transform="translate(612, 458)">
    <g class="eq-b1"><rect x="0" y="-12" width="3" height="12" fill="{C_BLUE}"/></g>
    <g class="eq-b2"><rect x="5" y="-13" width="3" height="13" fill="{C_RED}"/></g>
    <g class="eq-b3"><rect x="10" y="-11" width="3" height="11" fill="{C_CYAN}"/></g>
    <g class="eq-b4"><rect x="15" y="-13" width="3" height="13" fill="{C_BLUE}"/></g>
  </g>
  <text x="880" y="456" text-anchor="end" font-family="P3Mono" font-size="10.5" font-weight="700" fill="{C_BLUE}">♫ {escape(p['now_playing'])}</text>
</svg>
"""


# =============================================================================
# MODULAR CLICKABLE P3R COMMAND BUTTONS (Active Button Sheen Animation)
# =============================================================================
def build_command_button(
    prefix: str,
    label: str,
    width: int = 168,
    height: int = 38,
    active: bool = False,
) -> str:
    """Razor-sharp skewed Persona 3 Reload clickable command button SVG."""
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
    <clipPath id="btnClip">
      <polygon points="10,4 {width-6},4 {width-13},{height-3} 4,{height-3}"/>
    </clipPath>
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
    parser = argparse.ArgumentParser(description="Build Persona 3 Reload GitHub README SVGs")
    parser.add_argument("--fetch-github", action="store_true", help="Fetch live GitHub telemetry")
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

    outputs = {
        OUT_DIR / "01_hero_main_menu.svg": build_hero_main_menu(cfg, now_local, phase, phase_label),
        OUT_DIR / "02_equip_stack.svg": build_equip_stack(cfg),
        OUT_DIR / "03_skill_languages.svg": build_skill_languages(cfg),
        OUT_DIR / "04_projects_social_link.svg": build_projects_social_link(cfg),
        OUT_DIR / "05_github_stats_triangle.svg": build_github_stats_triangle(cfg, stats, now_utc),
        OUT_DIR / "06_config_contact.svg": build_config_contact(cfg),
    }

    nav_prefixes = ["01", "02", "03", "04", "05"]
    for i, item in enumerate(cfg["hero_menu"][:5]):
        outputs[BTN_DIR / f"nav_{item['id']}.svg"] = build_command_button(
            nav_prefixes[i], item["label"], width=172, height=38, active=bool(item.get("active"))
        )

    for idx, proj in enumerate(cfg["projects"][:5]):
        slug = re.sub(r"[^a-z0-9]+", "_", proj["name"].lower()).strip("_")
        short_lbl = proj["name"].replace("AWS Cloud VPC", "AWS VPC").upper()
        if len(short_lbl) > 11:
            short_lbl = short_lbl[:10]
        outputs[BTN_DIR / f"proj_{idx}_{slug}.svg"] = build_command_button(
            proj["numeral"], f"{short_lbl} ↗", width=172, height=38, active=bool(proj.get("active"))
        )

    ch_prefixes = ["MAIL", "IN", "WEB", "GIT"]
    for idx, ch in enumerate(cfg["config_contact"]["channels"][:4]):
        slug = ch["short"].lower()
        outputs[BTN_DIR / f"contact_{slug}.svg"] = build_command_button(
            ch_prefixes[idx], f"{ch['short']} ↗", width=214, height=40, active=(idx == 0)
        )

    for path, content in outputs.items():
        ET.fromstring(content)  # Strict XML validation before saving
        path.write_text(content, encoding="utf-8")
        print(f"Built {path.relative_to(ROOT)} ({path.stat().st_size / 1024:.1f} KB)")

    print(
        f"Summary -> date={now_local.strftime('%Y-%m-%d %H:%M')} moon={phase_label} "
        f"commits={stats['commits_year']} repos={stats['public_repos']} followers={stats['followers']}"
    )


if __name__ == "__main__":
    main()
