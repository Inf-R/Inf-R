#!/usr/bin/env python3
"""
Persona 3 Reload Authentic Menu UI SVG Generator for GitHub Profile README.

- 0% AI-generated imagery: composites clean, deterministic cutouts extracted from
  the user's own Persona 3 Reload reference videos with hand-crafted SVG geometry,
  subtle CSS keyframe motion, and subsetted OFL open-source fonts embedded directly
  inside each SVG (guaranteeing zero font fallback across GitHub & mobile).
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
C_GREY_WM = "#B7C0CE"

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
_IMG_CACHE: dict[tuple[str, int, int, str, int], str] = {}


def load_config() -> dict[str, Any]:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def embed_font_css(aliases: list[str], extra_chars: str = "") -> str:
    """Subset each requested OFL TTF to printable ASCII + extra chars and return @font-face CSS."""
    base_chars = "".join(chr(c) for c in range(32, 127)) + "·★—↗•©♫"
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
        # Combine with existing alpha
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


def compute_moon_phase(now_utc: dt.datetime) -> tuple[float, str]:
    """Return lunar cycle phase [0, 1) and Persona 3 style phase label."""
    # Reference known New Moon: 2000-01-06 18:14 UTC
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
    # Lit fraction terminator using two elliptical arcs
    # phase: 0 = new, 0.25 = first quarter (right lit), 0.5 = full, 0.75 = last quarter (left lit)
    dark_bg = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#14234E" stroke="{C_GOLD}" stroke-width="1.3"/>'
    if phase < 0.03 or phase > 0.97:
        return dark_bg
    if 0.47 <= phase <= 0.53:
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{C_GOLD}" class="moon-glow"/>'

    # Terminator x-radius rx = |cos(2*pi*phase)| * r
    angle = 2.0 * math.pi * phase
    rx = abs(math.cos(angle)) * r
    top_y = cy - r
    bot_y = cy + r
    if phase < 0.5:
        # Waxing: right limb lit (outer sweep=1)
        inner_sweep = 0 if phase < 0.25 else 1
        d = (
            f"M {cx:.2f} {top_y:.2f} "
            f"A {r:.2f} {r:.2f} 0 0 1 {cx:.2f} {bot_y:.2f} "
            f"A {rx:.2f} {r:.2f} 0 0 {inner_sweep} {cx:.2f} {top_y:.2f} Z"
        )
    else:
        # Waning: left limb lit (outer sweep=0)
        inner_sweep = 0 if phase < 0.75 else 1
        d = (
            f"M {cx:.2f} {top_y:.2f} "
            f"A {r:.2f} {r:.2f} 0 0 0 {cx:.2f} {bot_y:.2f} "
            f"A {rx:.2f} {r:.2f} 0 0 {inner_sweep} {cx:.2f} {top_y:.2f} Z"
        )
    return f'{dark_bg}<path d="{d}" fill="{C_GOLD}" class="moon-glow"/>'


def fetch_github_stats(username: str, fallback: dict[str, Any]) -> dict[str, Any]:
    """Fetch live public stats via GitHub GraphQL (if token) or public REST/profile fallback."""
    stats = json.loads(json.dumps(fallback))
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    headers = {"User-Agent": "P3R-Profile-Builder/1.0"}

    # 1. Try GraphQL when GITHUB_TOKEN is present (exact 12-month contributions + languages)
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

    # 2. Public REST + contributions HTML fallback (no token needed)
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
# 1. HERO BANNER — MAIN MENU UNDERWATER (from Color_Your_Night.mp4 + Menus.mp4)
# =============================================================================
def build_hero_main_menu(cfg: dict[str, Any], now_local: dt.datetime, phase: float, phase_label: str) -> str:
    w, h = 900, 506
    p = cfg["profile"]
    menu = cfg["hero_menu"]
    bg_uri = embed_image("hero_underwater_bg.png", 960, fmt="JPEG", quality=87)
    font_css = embed_font_css(
        ["P3Display", "P3CondBold", "P3CondItalic", "P3SansSemi", "P3SansBold", "P3Mono", "P3MonoMed"]
    )

    date_str = f"{now_local.month}/{now_local.day}"
    dow_str = now_local.strftime("%a").upper()
    hour = now_local.hour
    tod = "DARK HOUR" if hour == 0 else ("MORNING" if hour < 12 else ("AFTERNOON" if hour < 17 else "EVENING"))

    # Authentic curved vertical cascade of P3R main menu items (matching main_clean.png)
    # Item 0 is active (white wedge + magenta top-right rim + offset black text + red foreground!)
    slots = [
        (430, 178, -9.5, 58),
        (454, 224, -6.0, 44),
        (444, 267, -2.5, 44),
        (456, 310, 1.5, 43),
        (438, 353, 5.5, 43),
    ]
    menu_svg_parts: list[str] = []
    for idx, item in enumerate(menu[:5]):
        mx, my, ang, fsize = slots[idx]
        lbl = escape(item["label"].upper())
        sub_up = escape(item["sub"].upper())
        if item.get("active"):
            menu_svg_parts.append(f"""
    <g transform="translate({mx}, {my}) rotate({ang})" class="active-float">
      <!-- Iconic P3R Hot Magenta Rim + Stark White Razor Wedge -->
      <polygon points="-24,-46 218,-56 196,10 -18,12" fill="{C_MAGENTA}"/>
      <polygon points="-22,-42 212,-50 192,12 -16,14" fill="{C_WHITE}"/>
      <!-- Offset black under-shadow typography -->
      <text x="6" y="4" font-family="P3Display" font-size="{fsize}" font-weight="800" font-style="italic" fill="{C_INK}" letter-spacing="1">{lbl}</text>
      <!-- Signal Red foreground active command -->
      <text x="10" y="-1" font-family="P3Display" font-size="{fsize}" font-weight="800" font-style="italic" fill="{C_RED}" letter-spacing="1">{lbl}</text>
      <!-- Crisp role hint pill on right tip -->
      <text x="218" y="-14" font-family="P3Mono" font-size="11" font-weight="700" fill="{C_WHITE}" fill-opacity="0.92" letter-spacing="1.4">{sub_up}</text>
    </g>""")
        else:
            fill_c = C_CYAN_SOFT if idx % 2 == 1 else "#28C8FF"
            op = "0.95" if idx % 2 == 1 else "0.86"
            menu_svg_parts.append(f"""
    <g transform="translate({mx}, {my}) rotate({ang})">
      <text x="2" y="3" font-family="P3Display" font-size="{fsize}" font-weight="800" font-style="italic" fill="#00165E" fill-opacity="0.45" letter-spacing="1">{lbl}</text>
      <text x="0" y="0" font-family="P3Display" font-size="{fsize}" font-weight="800" font-style="italic" fill="{fill_c}" fill-opacity="{op}" letter-spacing="1">{lbl}</text>
      <text x="176" y="-8" font-family="P3Mono" font-size="10.5" font-weight="700" fill="#B6F4FF" fill-opacity="0.72" letter-spacing="1.2">// {sub_up}</text>
    </g>""")

    moon_glyph = moon_svg_glyph(854, 42, 14.5, phase)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(p['display_name'])} — Persona 3 Reload Underwater Main Menu">
  <title>{escape(p['display_name'])} (@{escape(p['handle'])}) — {escape(p['role'])}</title>
  <style>
    {font_css}
    .caustic-ray {{ animation: rayDrift 9s ease-in-out infinite alternate; }}
    @keyframes rayDrift {{
      0% {{ opacity: 0.16; transform: translateX(0px); }}
      100% {{ opacity: 0.34; transform: translateX(-18px); }}
    }}
    .bub1 {{ animation: rise1 7.5s ease-in-out infinite; }}
    .bub2 {{ animation: rise2 9.5s ease-in-out 1.4s infinite; }}
    .bub3 {{ animation: rise1 8.5s ease-in-out 3.2s infinite; }}
    @keyframes rise1 {{
      0% {{ transform: translateY(14px); opacity: 0; }}
      20% {{ opacity: 0.55; }}
      85% {{ opacity: 0.35; }}
      100% {{ transform: translateY(-38px); opacity: 0; }}
    }}
    @keyframes rise2 {{
      0% {{ transform: translateY(10px); opacity: 0; }}
      25% {{ opacity: 0.45; }}
      80% {{ opacity: 0.25; }}
      100% {{ transform: translateY(-48px); opacity: 0; }}
    }}
    .moon-glow {{ animation: mPulse 3.6s ease-in-out infinite; }}
    @keyframes mPulse {{ 0%, 100% {{ opacity: 0.88; }} 50% {{ opacity: 1; }} }}
    .active-float {{ animation: cmdBreath 3.2s ease-in-out infinite; }}
    @keyframes cmdBreath {{
      0%, 100% {{ filter: drop-shadow(0 0 0px rgba(255,41,120,0)); }}
      50% {{ filter: drop-shadow(0 0 6px rgba(24,224,248,0.35)); }}
    }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="heroRay" x1="0.7" y1="0" x2="0.3" y2="1">
      <stop offset="0%" stop-color="{C_CYAN}" stop-opacity="0.55"/>
      <stop offset="60%" stop-color="{C_AZURE}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{C_BLUE}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="heroBotScrim" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#020D47" stop-opacity="0"/>
      <stop offset="100%" stop-color="#020B3D" stop-opacity="0.78"/>
    </linearGradient>
  </defs>

  <!-- Authentic Persona 3 Reload Underwater Backdrop (extracted directly from Drive Color_Your_Night.mp4) -->
  <image href="{bg_uri}" x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>

  <!-- Subtle animated underwater light shafts -->
  <g class="caustic-ray">
    <polygon points="560,0 645,0 500,506 420,506" fill="url(#heroRay)"/>
    <polygon points="715,0 790,0 665,506 595,506" fill="url(#heroRay)"/>
  </g>

  <!-- Subtle rising bubbles -->
  <circle cx="395" cy="390" r="4.5" fill="none" stroke="{C_CYAN_SOFT}" stroke-width="1.3" class="bub1"/>
  <circle cx="412" cy="435" r="2.5" fill="{C_CYAN_SOFT}" class="bub2"/>
  <circle cx="785" cy="330" r="5" fill="none" stroke="{C_CYAN_SOFT}" stroke-width="1.2" class="bub3"/>
  <circle cx="810" cy="285" r="2.5" fill="{C_WHITE}" class="bub1"/>

  <!-- Bottom right contrast scrim for sharp legibility -->
  <rect x="330" y="380" width="570" height="126" fill="url(#heroBotScrim)"/>

  <!-- Left cropped vertical watermark (exact motif from main_clean.png) -->
  <g transform="translate(36, 488) rotate(-90)" opacity="0.92">
    <text x="0" y="0" font-family="P3Display" font-size="64" font-weight="800" font-style="italic" fill="{C_INK}" letter-spacing="4">MAIN</text>
    <text x="155" y="0" font-family="P3Display" font-size="64" font-weight="800" font-style="italic" fill="#7D8799" letter-spacing="2">01</text>
  </g>

  <!-- Top-Left Minimalist White Wallet-style Profile Tag (matching ¥22,450 box in Menus.mp4) -->
  <g transform="translate(22, 18)">
    <rect x="0" y="0" width="196" height="54" fill="{C_WHITE}" fill-opacity="0.96" stroke="{C_INK}" stroke-width="1.5"/>
    <rect x="0" y="0" width="5" height="54" fill="{C_BLUE}"/>
    <text x="14" y="27" font-family="P3SansBold" font-size="20" font-weight="700" fill="{C_INK}" letter-spacing="0.5">@{escape(p['handle'])}</text>
    <text x="14" y="44" font-family="P3MonoMed" font-size="10.5" font-weight="500" fill="#2A3A63">{escape(p['location'])} · live profile</text>
  </g>

  <!-- Top-Right Live Date & Astronomical Moon Phase HUD (matching 5/13 Wed Evening + Moon) -->
  <g transform="translate(0, 0)">
    <polygon points="642,14 886,14 876,68 628,68" fill="{C_NAVY_DEEP}" fill-opacity="0.82"/>
    <polygon points="635,14 642,14 628,68 621,68" fill="{C_CYAN}"/>
    <text x="652" y="45" font-family="P3Display" font-size="30" font-weight="800" font-style="italic" fill="{C_WHITE}">{date_str}</text>
    <rect x="720" y="24" width="38" height="17" fill="{C_WHITE}"/>
    <text x="739" y="36.5" text-anchor="middle" font-family="P3CondBold" font-size="12" font-weight="700" fill="{C_NAVY_DEEP}">{dow_str}</text>
    <text x="765" y="38" font-family="P3CondItalic" font-size="14" font-weight="700" font-style="italic" fill="{C_CYAN_SOFT}">{tod}</text>
    <text x="720" y="57" font-family="P3Mono" font-size="9.5" font-weight="700" fill="{C_GOLD}" letter-spacing="1">{phase_label}</text>
    {moon_glyph}
  </g>

  <!-- Iconic Floating P3R Underwater Command Menu Stack -->
  {''.join(menu_svg_parts)}

  <!-- Bottom-Right Engineer Identity Plate (matching 'Use a Skill / Command' prompt layout) -->
  <g transform="translate(0, 0)">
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
# 2. EQUIP MENU — TECH STACK LOADOUT (faithful to hd_equip.png + equip_makoto.png)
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
    caustics_uri = embed_image("water_caustics_strip.png", 520, fmt="JPEG", quality=84)
    makoto_uri = embed_image("equip_makoto.png", 440, fmt="PNG")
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
    <!-- Category pill above active bar -->
    <polygon points="22,-16 146,-16 140,-1 16,-1" fill="#04103A"/>
    <text x="26" y="-5" font-family="P3CondItalic" font-size="12" font-weight="700" font-style="italic" fill="{C_CYAN_SOFT}" letter-spacing="0.8">{cat}</text>
    <!-- Stark white active bar (exact hd_equip.png Weapon slot!) -->
    <polygon points="0,0 578,0 566,42 0,42" fill="{C_WHITE}"/>
    <polygon points="578,0 586,0 574,42 566,42" fill="{C_RED}"/>
    <g transform="translate(30, 4)">{icon}</g>
    <text x="82" y="21" font-family="P3SansBold" font-size="15.5" font-weight="700" fill="{C_INK}">{title}</text>
    <text x="82" y="36" font-family="P3Mono" font-size="10" font-weight="700" fill="#2A4485">{secondary}</text>
    <text x="478" y="27" text-anchor="end" font-family="P3CondItalic" font-size="13.5" font-weight="700" font-style="italic" fill="#1C3473">{s_lbl} ·</text>
    <text x="556" y="28" text-anchor="end" font-family="P3Display" font-size="21.5" font-weight="800" font-style="italic" fill="{C_INK}">{s_val}</text>
  </g>""")
        else:
            rows_svg.append(f"""
  <g transform="translate(0, {ry})">
    <text x="28" y="-3" font-family="P3CondItalic" font-size="12" font-weight="700" font-style="italic" fill="#6390D9" letter-spacing="0.7">{cat}</text>
    <g transform="translate(30, 3)">{icon}</g>
    <text x="82" y="20" font-family="P3SansBold" font-size="15" font-weight="700" fill="{C_CYAN_SOFT}">{title}</text>
    <text x="82" y="36" font-family="P3Mono" font-size="10" font-weight="700" fill="#77B8F5">{secondary}</text>
    <text x="466" y="24" text-anchor="end" font-family="P3CondItalic" font-size="13" font-weight="700" font-style="italic" fill="#50A8E8">{s_lbl} ·</text>
    <text x="542" y="25" text-anchor="end" font-family="P3Display" font-size="19.5" font-weight="800" font-style="italic" fill="{C_CYAN}">{s_val}</text>
  </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="EQUIP — Tech Stack Loadout">
  <title>EQUIP — Backend &amp; Cloud Tech Stack</title>
  <style>
    {font_css}
    .shard-drift {{ animation: sFloat 5.5s ease-in-out infinite alternate; }}
    @keyframes sFloat {{ 0% {{ transform: translateY(0px); }} 100% {{ transform: translateY(-7px); }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <clipPath id="eqTopRightClip">
      <polygon points="565,0 900,0 900,320 790,320"/>
    </clipPath>
  </defs>

  <!-- Main deep navy background matching hd_equip.png -->
  <rect x="0" y="0" width="{w}" height="{h}" fill="{C_NAVY}"/>

  <!-- Underwater caustics peeking at top-right (from Drive video!) -->
  <g clip-path="url(#eqTopRightClip)">
    <image href="{caustics_uri}" x="520" y="-10" width="400" height="260" preserveAspectRatio="xMidYMid slice"/>
    <rect x="520" y="0" width="380" height="320" fill="#0066FF" fill-opacity="0.22"/>
  </g>

  <!-- Giant subtle EQUIP watermark behind lower-left dark panel -->
  <text x="16" y="476" font-family="P3Display" font-size="146" font-weight="800" font-style="italic" fill="#0E256E" letter-spacing="4">EQUIP</text>

  <!-- Iconic crisp white diagonal slab slashing down to the right -->
  <polygon points="512,0 606,0 848,496 742,496" fill="{C_WHITE}"/>
  <!-- Secondary grey geometric shard at top-right edge (from hd_equip.png) -->
  <polygon points="750,0 858,0 854,108" fill="#8C99B0" fill-opacity="0.88" class="shard-drift"/>
  <polygon points="756,0 852,0 848,96" fill="{C_WHITE}" class="shard-drift"/>

  <!-- Top Header Strip (< LB  RANGGA // TECH STACK  RB >) -->
  <polygon points="0,0 544,0 520,66 0,66" fill="{C_WHITE}"/>
  <polygon points="0,0 544,0 534,26 0,26" fill="{C_NAVY_DEEP}"/>
  <!-- Black angled EQUIP badge on top-left -->
  <polygon points="0,0 132,0 114,66 0,66" fill="{C_INK}"/>
  <text x="18" y="47" font-family="P3Display" font-size="34" font-weight="800" font-style="italic" fill="{C_WHITE}" letter-spacing="1.5" transform="rotate(-8 56 40)">EQUIP</text>

  <!-- LB / RB authentic P3R bumper indicators -->
  <text x="148" y="24" font-family="P3Display" font-size="19" font-weight="800" font-style="italic" fill="{C_RED}">&lt;</text>
  <text x="164" y="24" font-family="P3Display" font-size="22" font-weight="800" font-style="italic" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="0.8">LB</text>
  <text x="444" y="24" font-family="P3Display" font-size="22" font-weight="800" font-style="italic" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="0.8">RB</text>
  <text x="476" y="24" font-family="P3Display" font-size="19" font-weight="800" font-style="italic" fill="{C_RED}">&gt;</text>

  <text x="164" y="54" font-family="P3SansBold" font-size="18" font-weight="700" fill="{C_INK}" letter-spacing="0.4">Tech Stack &amp; Infrastructure Loadout</text>

  <!-- 5 Equip Stack Rows -->
  {''.join(rows_svg)}

  <!-- Bottom-Left Effect & Info Box (exact hd_equip.png layout) -->
  <g transform="translate(30, 412)">
    <rect x="0" y="0" width="66" height="20" rx="10" fill="{C_CYAN_SOFT}"/>
    <text x="33" y="14" text-anchor="middle" font-family="P3SansBold" font-size="12" font-weight="700" fill="{C_INK}">Effect</text>
    <text x="78" y="15" font-family="P3SansBold" font-size="14" font-weight="700" fill="{C_CYAN_SOFT}">+{escape(eq['effect_badge'])}</text>

    <rect x="26" y="29" width="40" height="15" rx="7.5" fill="none" stroke="{C_CYAN_SOFT}" stroke-width="1.2"/>
    <text x="46" y="40" text-anchor="middle" font-family="P3Mono" font-size="9.5" font-weight="700" fill="{C_CYAN_SOFT}">Info</text>
    <text x="78" y="41" font-family="P3SansSemi" font-size="12.5" font-weight="600" fill="{C_WHITE}" fill-opacity="0.92">{escape(eq['info_line_1'])}</text>
    <text x="78" y="59" font-family="P3SansSemi" font-size="12.5" font-weight="600" fill="{C_WHITE}" fill-opacity="0.92">{escape(eq['info_line_2'])}</text>
  </g>

  <!-- Authentic transparent cutout of Makoto floating pose (extracted directly from Drive Menus.mp4) -->
  <image href="{makoto_uri}" x="556" y="274" width="352" height="214" preserveAspectRatio="xMaxYMax meet"/>

  <!-- Bottom-right crisp P3R prompt bar with dark contrast ribbon -->
  <polygon points="622,446 900,446 900,496 604,496" fill="{C_NAVY_DEEP}" fill-opacity="0.90"/>
  <polygon points="616,446 622,446 604,496 598,496" fill="{C_CYAN}"/>
  <line x1="630" y1="471" x2="884" y2="471" stroke="{C_WHITE}" stroke-width="1.1" stroke-opacity="0.75"/>
  <text x="880" y="465" text-anchor="end" font-family="P3SansBoldIt" font-size="13" font-weight="700" font-style="italic" fill="{C_WHITE}">Core Backend &amp; Cloud Loadout</text>
  <text x="880" y="486" text-anchor="end" font-family="P3Mono" font-size="10" font-weight="700" fill="{C_CYAN_SOFT}">01 // EQUIP · PRODUCTION STACK</text>
</svg>
"""


# =============================================================================
# 3. SKILL MENU — PROGRAMMING LANGUAGES (clean pure P3R UI + underwater strip)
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
    # 2 columns x 4 rows of razor-sharp slanted P3R skill slots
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

        # Diagonal P3R stat bar cleanly separated from the tier pill (x=226..356)
        bar_x = 226
        bar_w = 130
        fill_w = round(bar_w * lvl / 100.0, 1)
        name_size = 20 if len(item["name"]) >= 11 else 23

        if is_primary:
            cards_svg.append(f"""
  <g transform="translate({cx}, {cy})">
    <polygon points="8,0 374,0 364,56 -2,56" fill="{C_WHITE}"/>
    <polygon points="374,0 382,0 372,56 364,56" fill="{C_RED}"/>
    <polygon points="10,4 16,4 8,52 2,52" fill="{C_BLUE}"/>
    <text x="26" y="26" font-family="P3Display" font-size="25" font-weight="800" font-style="italic" fill="{C_INK}">{name}</text>
    <polygon points="164,9 216,9 210,25 158,25" fill="{C_RED}"/>
    <text x="187" y="20.5" text-anchor="middle" font-family="P3Mono" font-size="9.5" font-weight="700" fill="{C_WHITE}">{tier}</text>
    <!-- P3R slanted proficiency bar -->
    <polygon points="{bar_x+4},12 {bar_x+bar_w+4},12 {bar_x+bar_w},22 {bar_x},22" fill="#D5DFF2"/>
    <polygon points="{bar_x+4},12 {bar_x+fill_w+4:.1f},12 {bar_x+fill_w:.1f},22 {bar_x},22" fill="{C_BLUE}"/>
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
    <!-- P3R slanted proficiency bar -->
    <polygon points="{bar_x+4},12 {bar_x+bar_w+4},12 {bar_x+bar_w},22 {bar_x},22" fill="#13255E"/>
    <polygon points="{bar_x+4},12 {bar_x+fill_w+4:.1f},12 {bar_x+fill_w:.1f},22 {bar_x},22" fill="url(#skBarGrad)"/>
    <text x="26" y="45" font-family="P3Mono" font-size="10" font-weight="700" fill="#8CD8FF">{note}</text>
  </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="SKILL — Programming Languages">
  <title>SKILL — Programming Languages</title>
  <style>
    {font_css}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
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
  </defs>

  <!-- Main deep cobalt-navy canvas -->
  <rect x="0" y="0" width="{w}" height="{h}" fill="url(#skBg)"/>

  <!-- Real underwater caustics ribbon at top-right (from Drive video!) -->
  <g clip-path="url(#skTopStrip)" opacity="0.52">
    <image href="{caustics_uri}" x="380" y="-12" width="540" height="160" preserveAspectRatio="xMidYMid slice"/>
  </g>

  <!-- Iconic white diagonal left edge + giant vertical SKILL watermark (matching skill_clean.png!) -->
  <polygon points="0,0 122,0 64,396 0,396" fill="{C_WHITE}"/>
  <polygon points="122,0 130,0 72,396 64,396" fill="{C_CYAN}"/>
  <g transform="translate(68, 372) rotate(-81.5)">
    <text x="0" y="0" font-family="P3Display" font-size="112" font-weight="800" font-style="italic" fill="#C7D0DF" letter-spacing="4">SKILL</text>
  </g>

  <!-- Header Title & COST-style Language Summary Badge -->
  <text x="136" y="46" font-family="P3Display" font-size="38" font-weight="800" font-style="italic" fill="{C_WHITE}" letter-spacing="1.2">SKILL // PROGRAMMING LANGUAGES</text>
  <text x="136" y="68" font-family="P3SansSemi" font-size="13" font-weight="600" fill="{C_CYAN_SOFT}">{escape(sk['subtitle'])}</text>

  <!-- Top-Right COST-style Badge (matching COST 3 SP in skill_clean.png) -->
  <g transform="translate(724, 16)">
    <text x="150" y="20" text-anchor="end" font-family="P3Display" font-size="22" font-weight="800" font-style="italic" fill="{C_WHITE}">PRIMARY</text>
    <polygon points="14,27 154,27 148,49 8,49" fill="{C_INK}"/>
    <text x="26" y="43" font-family="P3Display" font-size="18" font-weight="800" font-style="italic" fill="{C_GOLD}">GO</text>
    <text x="64" y="42.5" font-family="P3Mono" font-size="11" font-weight="700" fill="{C_CYAN_SOFT}">+ 7 LANGS</text>
  </g>

  <!-- 8 Language Skill Cards -->
  {''.join(cards_svg)}
</svg>
"""


# =============================================================================
# 4. SOCIAL LINK LIST — FEATURED PROJECTS (faithful to hd_social_link_list.png)
# =============================================================================
def build_projects_social_link(cfg: dict[str, Any]) -> str:
    w, h = 900, 506
    projects = cfg["projects"]
    makoto_uri = embed_image("slink_makoto.png", 520, fmt="PNG", feather_left_px=48)
    font_css = embed_font_css(["P3Display", "P3CondBold", "P3CondItalic", "P3SansBold", "P3SansSemi", "P3Mono"])

    cards_svg: list[str] = []
    # 5 angled stacked cards on the left — compact width so Makoto's Tarot card shines unobstructed!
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

        if active:
            cards_svg.append(f"""
  <g transform="translate({24 + x_shift}, {ry})">
    <!-- Vivid Red outer right-edge accent (exact 0 Fool card in hd_social_link_list.png!) -->
    <polygon points="4,0 404,0 416,69 14,69" fill="{C_RED}"/>
    <!-- Stark White active card body -->
    <polygon points="0,3 397,3 408,69 10,69" fill="{C_WHITE}"/>
    <!-- Black tilted Tarot numeral badge -->
    <g transform="translate(10, 6) rotate(-7)">
      <rect x="0" y="0" width="30" height="39" fill="{C_INK}" stroke="{C_WHITE}" stroke-width="2"/>
      <text x="15" y="28" text-anchor="middle" font-family="P3Display" font-size="24" font-weight="800" font-style="italic" fill="{C_WHITE}">{num}</text>
    </g>
    <!-- Project Title + Metric -->
    <text x="50" y="33" font-family="P3Display" font-size="28" font-weight="800" font-style="italic" fill="{C_INK}" letter-spacing="0.4">{name}</text>
    <text x="318" y="30" text-anchor="end" font-family="P3CondBold" font-size="11.5" font-weight="700" fill="#4B5675" letter-spacing="1">{blbl}</text>
    <text x="394" y="34" text-anchor="end" font-family="P3Display" font-size="25" font-weight="800" font-style="italic" fill="{C_INK}">{bval}</text>
    <!-- Pitch-black bottom tech stack strip -->
    <polygon points="16,41 394,41 400,63 21,63" fill="{C_INK}"/>
    <text x="208" y="55.5" text-anchor="middle" font-family="P3Mono" font-size="9.3" font-weight="700" fill="{C_WHITE}">{stack}</text>
  </g>""")
        else:
            cards_svg.append(f"""
  <g transform="translate({24 + x_shift}, {ry})">
    <!-- Deep Navy angled card body (exact I..IV cards in hd_social_link_list.png!) -->
    <polygon points="0,0 396,0 408,68 12,68" fill="#081A52" fill-opacity="0.96"/>
    <!-- Cyan-outlined tilted Tarot numeral badge -->
    <g transform="translate(10, 5) rotate(-7)">
      <rect x="0" y="0" width="30" height="38" fill="#04123D" stroke="{C_CYAN_SOFT}" stroke-width="1.8"/>
      <text x="15" y="27" text-anchor="middle" font-family="P3Display" font-size="21" font-weight="800" font-style="italic" fill="{C_CYAN_SOFT}">{num}</text>
    </g>
    <!-- Project Title + Metric -->
    <text x="50" y="32" font-family="P3Display" font-size="26" font-weight="800" font-style="italic" fill="{C_CYAN_SOFT}" letter-spacing="0.4">{name}</text>
    <text x="320" y="29" text-anchor="end" font-family="P3CondBold" font-size="11" font-weight="700" fill="#6BB8FF" letter-spacing="1">{blbl}</text>
    <text x="392" y="33" text-anchor="end" font-family="P3Display" font-size="24" font-weight="800" font-style="italic" fill="{C_CYAN_SOFT}">{bval}</text>
    <!-- Electric cyan bottom tech stack strip -->
    <polygon points="16,40 392,40 398,61 21,61" fill="{C_CYAN_SOFT}"/>
    <text x="207" y="54" text-anchor="middle" font-family="P3Mono" font-size="9.3" font-weight="700" fill="{C_INK}">{stack}</text>
  </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="LIST — Featured Projects">
  <title>LIST — Featured Backend &amp; Cloud Projects</title>
  <style>
    {font_css}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="slWaterBg" x1="0" y1="0" x2="0.1" y2="1">
      <stop offset="0%" stop-color="#2CE2FF"/>
      <stop offset="30%" stop-color="#089BFF"/>
      <stop offset="100%" stop-color="#0026B8"/>
    </linearGradient>
    <linearGradient id="slBlend" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#0A8DF8" stop-opacity="1"/>
      <stop offset="38%" stop-color="#0A8DF8" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#0A8DF8" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <!-- Underwater cyan-to-cobalt left base matching hd_social_link_list.png -->
  <rect x="0" y="0" width="{w}" height="{h}" fill="url(#slWaterBg)"/>

  <!-- Authentic right half: Makoto holding Tarot card + diagonal white shadow (feathered left edge!) -->
  <image href="{makoto_uri}" x="386" y="0" width="514" height="506" preserveAspectRatio="xMinYMid slice"/>

  <!-- Top-Left LIST Header -->
  <text x="24" y="60" font-family="P3Display" font-size="48" font-weight="800" font-style="italic" fill="{C_WHITE}" letter-spacing="1">LIST</text>
  <polygon points="130,26 346,26 336,52 120,52" fill="{C_NAVY_DEEP}" fill-opacity="0.88"/>
  <polygon points="120,26 126,26 116,52 110,52" fill="{C_RED}"/>
  <text x="138" y="43.5" font-family="P3Mono" font-size="11.5" font-weight="700" fill="{C_CYAN_SOFT}" letter-spacing="1.2">FEATURED PROJECTS</text>

  <!-- Left decorative diagonal scroll rail (matching hd_social_link_list.png) -->
  <line x1="12" y1="100" x2="32" y2="480" stroke="{C_INK}" stroke-width="5"/>
  <line x1="12" y1="100" x2="19" y2="215" stroke="{C_WHITE}" stroke-width="5"/>

  <!-- 5 Stacked Social Link Project Cards -->
  {''.join(cards_svg)}

  <!-- Bottom-right crisp P3R prompt with dark contrast ribbon -->
  <polygon points="592,445 900,445 900,506 572,506" fill="{C_NAVY_DEEP}" fill-opacity="0.90"/>
  <polygon points="586,445 592,445 572,506 566,506" fill="{C_CYAN}"/>
  <line x1="600" y1="474" x2="882" y2="474" stroke="{C_WHITE}" stroke-width="1.2" stroke-opacity="0.82"/>
  <text x="878" y="467" text-anchor="end" font-family="P3CondItalic" font-size="15" font-weight="700" font-style="italic" fill="{C_WHITE}">Select a project button below to open repo</text>
  <text x="878" y="492" text-anchor="end" font-family="P3Mono" font-size="10.2" font-weight="700" fill="{C_CYAN_SOFT}">00 BlitzGate · 500 VUs · 0% Oversell</text>
</svg>
"""


# =============================================================================
# 5. SOCIAL STATS TRIANGLE — GITHUB TELEMETRY (faithful to hd_social_stats.png)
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

    # Concentric circles helper matching hd_social_stats.png
    def stat_rings(cx: float, cy: float, r: float, core_fill: str, ring_stroke: str) -> str:
        parts = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{core_fill}" fill-opacity="0.86"/>']
        for dr, op in [(12, 0.55), (24, 0.42), (36, 0.30), (48, 0.20)]:
            parts.append(
                f'<circle cx="{cx}" cy="{cy}" r="{r + dr}" fill="none" stroke="{ring_stroke}" '
                f'stroke-width="2.1" stroke-opacity="{op}"/>'
            )
        return "\n    ".join(parts)

    # Top Languages segmented bar at bottom-left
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
    .prism-glow {{ animation: pPulse 4.2s ease-in-out infinite; }}
    @keyframes pPulse {{
      0%, 100% {{ opacity: 0.82; filter: drop-shadow(0 0 4px rgba(130,240,255,0.55)); }}
      50% {{ opacity: 1.0; filter: drop-shadow(0 0 11px rgba(130,240,255,0.95)); }}
    }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <clipPath id="stTopLeftClip">
      <polygon points="0,0 560,0 0,430"/>
    </clipPath>
    <linearGradient id="prismFill" x1="0.5" y1="0" x2="0.5" y2="1">
      <stop offset="0%" stop-color="{C_WHITE}" stop-opacity="0.88"/>
      <stop offset="55%" stop-color="{C_CYAN_SOFT}" stop-opacity="0.48"/>
      <stop offset="100%" stop-color="{C_BLUE}" stop-opacity="0.32"/>
    </linearGradient>
    <pattern id="prismGrid" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(-14)">
      <path d="M 9 0 L 0 0 0 9" fill="none" stroke="{C_WHITE}" stroke-width="0.65" stroke-opacity="0.55"/>
    </pattern>
  </defs>

  <!-- Main diagonal charcoal-navy field (exact #1E2333 from hd_social_stats.png!) -->
  <rect x="0" y="0" width="{w}" height="{h}" fill="{C_STATS_BG}"/>

  <!-- Top-Left faded underwater sky wedge (exact diagonal split from hd_social_stats.png!) -->
  <g clip-path="url(#stTopLeftClip)">
    <image href="{caustics_uri}" x="0" y="0" width="560" height="320" preserveAspectRatio="xMidYMid slice" opacity="0.48"/>
    <rect x="0" y="0" width="560" height="430" fill="#0B1F54" fill-opacity="0.56"/>
    <!-- Angled light-grey status card peeking behind -->
    <polygon points="-20,165 420,64 460,210 -20,335" fill="#9AA5B8" fill-opacity="0.72"/>
    <!-- Black slanted identity bar -->
    <polygon points="-20,130 435,28 446,66 -20,170" fill="{C_INK}" fill-opacity="0.92"/>
    <polygon points="-20,126 435,24 436,28 -20,130" fill="{C_RED}"/>
  </g>

  <!-- Crisp diagonal seam dividing top-left HUD from charcoal stats canvas -->
  <polygon points="540,0 900,0 900,496 0,496 0,404" fill="{C_STATS_BG}"/>

  <!-- Top-Left Tilted Header Group (exact -12.5deg angle of 'SOCIAL STATS' in hd_social_stats.png!) -->
  <g transform="translate(26, 62) rotate(-12.5)">
    <text x="64" y="6" font-family="P3Display" font-size="22" font-weight="800" font-style="italic" fill="#8292B2" letter-spacing="1">&lt; LB ··· RB &gt;</text>
    <text x="128" y="42" font-family="P3SansBold" font-size="16" font-weight="700" fill="{C_WHITE}">{escape(p['display_name'])}</text>
    <text x="128" y="66" font-family="P3Mono" font-size="11.5" font-weight="700" fill="{C_CYAN_SOFT}">@{escape(p['handle'])}</text>
    <text x="234" y="62" font-family="P3CondItalic" font-size="16" font-weight="700" font-style="italic" fill="#9EB0CF">LV</text>
    <text x="256" y="64" font-family="P3Display" font-size="30" font-weight="800" font-style="italic" fill="{C_WHITE}">{level}</text>
    <!-- Giant tilted GITHUB STATS title -->
    <text x="88" y="102" font-family="P3Display" font-size="42" font-weight="800" font-style="italic" fill="{C_WHITE}" letter-spacing="0.8">GITHUB STATS</text>
    <!-- Arcana blue diamond subtitle -->
    <polygon points="94,113 107,124 98,139 85,128" fill="{C_CYAN}"/>
    <text x="116" y="130" font-family="P3CondItalic" font-size="19" font-weight="700" font-style="italic" fill="{C_INK}">Backend &amp; Cloud</text>
  </g>

  <!-- ICONIC 3 INTERSECTING CONCENTRIC CIRCLES (exact geometry of hd_social_stats.png!) -->
  <g>
    <!-- Top Circle: Commits -->
    {stat_rings(574, 152, 74, '#63CAFF', '#3A7BD5')}
    <!-- Bottom-Left Circle: Repositories -->
    {stat_rings(468, 304, 74, '#368CFF', '#2661C9')}
    <!-- Bottom-Right Circle: Network / Stars -->
    {stat_rings(662, 336, 74, '#184BE8', '#1C48C2')}
  </g>

  <!-- CENTRAL GLOWING PRISM TRIANGLE (exact iconic core of Social Stats!) -->
  <g class="prism-glow">
    <polygon points="569,212 504,284 614,310" fill="url(#prismFill)"/>
    <polygon points="569,212 504,284 614,310" fill="url(#prismGrid)"/>
    <polygon points="569,212 504,284 614,310" fill="none" stroke="{C_WHITE}" stroke-width="3.2"/>
    <polygon points="569,212 504,284 614,310" fill="none" stroke="{C_MAGENTA}" stroke-width="1" stroke-opacity="0.55" transform="translate(-2,1)"/>
  </g>

  <!-- METRIC 1: TOP CIRCLE — COMMITS -->
  <g transform="translate(556, 150) rotate(-13)">
    <text x="0" y="12" font-family="P3Display" font-size="52" font-weight="800" font-style="italic" fill="{C_WHITE}" letter-spacing="-1">{commits}</text>
    <text x="74" y="4" font-family="P3CondItalic" font-size="30" font-weight="700" font-style="italic" fill="{C_WHITE}">Commits</text>
    <!-- Black skewed status ribbon with star badge -->
    <polygon points="44,18 228,18 224,41 40,41" fill="{C_INK}"/>
    <polygon points="40,18 68,18 64,41 36,41" fill="{C_BLUE}"/>
    <text x="52" y="34" text-anchor="middle" font-family="P3SansBold" font-size="13" fill="{C_CYAN_SOFT}">★</text>
    <text x="144" y="34" text-anchor="middle" font-family="P3SansSemi" font-size="12.5" font-weight="600" fill="{C_WHITE}">Last 12 Months</text>
  </g>

  <!-- METRIC 2: BOTTOM-LEFT CIRCLE — REPOS -->
  <g transform="translate(302, 314) rotate(-13)">
    <text x="0" y="14" font-family="P3CondItalic" font-size="30" font-weight="700" font-style="italic" fill="{C_WHITE}">Repos</text>
    <text x="82" y="20" font-family="P3Display" font-size="56" font-weight="800" font-style="italic" fill="{C_WHITE}">{repos}</text>
    <!-- Black skewed status ribbon -->
    <polygon points="-2,34 186,34 182,57 -6,57" fill="{C_INK}"/>
    <polygon points="-6,34 22,34 18,57 -10,57" fill="{C_BLUE}"/>
    <text x="6" y="50" text-anchor="middle" font-family="P3SansBold" font-size="13" fill="{C_CYAN_SOFT}">◆</text>
    <text x="102" y="50" text-anchor="middle" font-family="P3SansSemi" font-size="12.5" font-weight="600" fill="{C_WHITE}">Public Builds</text>
  </g>

  <!-- METRIC 3: BOTTOM-RIGHT CIRCLE — NETWORK & STARS -->
  <g transform="translate(612, 336) rotate(-13)">
    <text x="0" y="16" font-family="P3Display" font-size="54" font-weight="800" font-style="italic" fill="{C_WHITE}">{followers}</text>
    <text x="58" y="8" font-family="P3CondItalic" font-size="29" font-weight="700" font-style="italic" fill="{C_WHITE}">Network</text>
    <!-- Black skewed status ribbon -->
    <polygon points="32,26 226,26 222,49 28,49" fill="{C_INK}"/>
    <polygon points="28,26 56,26 52,49 24,49" fill="{C_BLUE}"/>
    <text x="40" y="42" text-anchor="middle" font-family="P3SansBold" font-size="13" fill="{C_GOLD}">★</text>
    <text x="138" y="42" text-anchor="middle" font-family="P3SansSemi" font-size="12.5" font-weight="600" fill="{C_WHITE}">Followers · ★ {stars} Stars</text>
  </g>

  <!-- Bottom-Left Top Languages Auto-Telemetry Strip -->
  <g transform="translate(0, 412)">
    <text x="28" y="-8" font-family="P3Mono" font-size="10.5" font-weight="700" fill="{C_CYAN_SOFT}" letter-spacing="1.2">TOP LANGUAGES // AUTO-SYNCED</text>
    {''.join(lang_bar_parts)}
    {''.join(lang_legend_parts)}
  </g>

  <!-- Bottom-Right Live Sync Stamp -->
  <text x="876" y="478" text-anchor="end" font-family="P3Mono" font-size="10" font-weight="700" fill="#89A4D4">GITHUB ACTIONS TELEMETRY · SYNCED {synced}</text>
</svg>
"""


# =============================================================================
# 6. CONFIG MENU — AVAILABILITY TOGGLES & CONTACT (faithful to config_clean.png)
# =============================================================================
def build_config_contact(cfg: dict[str, Any]) -> str:
    w, h = 900, 476
    cc = cfg["config_contact"]
    p = cfg["profile"]
    makoto_uri = embed_image("config_makoto.png", 500, fmt="JPEG", quality=87)
    font_css = embed_font_css(["P3Display", "P3CondBold", "P3CondItalic", "P3SansBold", "P3SansSemi", "P3SansBoldIt", "P3Mono"])

    rows_svg: list[str] = []

    # Top 3 Rows: Authentic P3R ON / OFF Pill Toggles (exact config_clean.png styling!)
    ty_start = 82
    for i, tog in enumerate(cc["toggles"][:3]):
        ry = ty_start + i * 44
        lbl = escape(tog["label"])
        is_on = bool(tog.get("on", True))
        hi = bool(tog.get("highlight", False))

        if hi:
            # Stark white highlight row with Signal Red top/right accent edge!
            rows_svg.append(f"""
  <g transform="translate(0, {ry})">
    <path d="M 0,-5 L 502,-5 Q 510,-5 510,3 L 510,27 Q 510,35 502,35 L 0,35 Z" fill="{C_RED}"/>
    <path d="M 0,-2 L 499,-2 Q 507,-2 507,5 L 507,28 Q 507,35 499,35 L 0,35 Z" fill="{C_WHITE}"/>
    <text x="278" y="22" text-anchor="end" font-family="P3SansBold" font-size="15.5" font-weight="700" fill="{C_INK}">{lbl}</text>
    <!-- P3R ON/OFF Pill inside white highlight row -->
    <rect x="296" y="4" width="186" height="24" rx="12" fill="{C_INK}"/>
    <rect x="{298 if is_on else 390}" y="6" width="90" height="20" rx="10" fill="{C_WHITE}"/>
    <text x="343" y="20.5" text-anchor="middle" font-family="P3SansBoldIt" font-size="13" font-weight="700" font-style="italic" fill="{C_INK if is_on else '#69779B'}">ON</text>
    <text x="435" y="20.5" text-anchor="middle" font-family="P3SansBoldIt" font-size="13" font-weight="700" font-style="italic" fill="{'#69779B' if is_on else C_INK}">OFF</text>
  </g>""")
        else:
            rows_svg.append(f"""
  <g transform="translate(0, {ry})">
    <text x="278" y="21" text-anchor="end" font-family="P3SansBold" font-size="15.5" font-weight="700" fill="{C_CYAN_SOFT}">{lbl}</text>
    <!-- Recessed dark navy ON/OFF pill -->
    <rect x="296" y="3" width="186" height="24" rx="12" fill="#070D26"/>
    <rect x="{298 if is_on else 390}" y="5" width="90" height="20" rx="10" fill="{C_WHITE}"/>
    <text x="343" y="19.5" text-anchor="middle" font-family="P3SansBoldIt" font-size="13" font-weight="700" font-style="italic" fill="{C_INK if is_on else '#53628A'}">ON</text>
    <text x="435" y="19.5" text-anchor="middle" font-family="P3SansBoldIt" font-size="13" font-weight="700" font-style="italic" fill="{'#53628A' if is_on else C_INK}">OFF</text>
  </g>""")

    # Bottom 4 Rows: Direct Contact Channels (exact 'Change Voice Language: [Japanese]' dark pill style!)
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
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="cfgFade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{C_CONFIG_BG}" stop-opacity="1"/>
      <stop offset="28%" stop-color="{C_CONFIG_BG}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="cfgMakotoClip">
      <rect x="460" y="0" width="440" height="394"/>
    </clipPath>
  </defs>

  <!-- Midnight navy background matching config_clean.png (#0E173B) -->
  <rect x="0" y="0" width="{w}" height="{h}" fill="{C_CONFIG_BG}"/>

  <!-- Authentic right-side Makoto holding glowing cyan MP3 player (extracted directly from Drive Menus.mp4!) -->
  <g clip-path="url(#cfgMakotoClip)">
    <image href="{makoto_uri}" x="468" y="4" width="436" height="422" preserveAspectRatio="xMaxYMax slice"/>
    <!-- Seamless vertical blend into #0E173B -->
    <rect x="464" y="0" width="115" height="394" fill="url(#cfgFade)"/>
  </g>

  <!-- Top-left [Info] pill + banner text (exact config_clean.png detail!) -->
  <rect x="64" y="24" width="38" height="16" rx="8" fill="none" stroke="{C_CYAN_SOFT}" stroke-width="1.3"/>
  <text x="83" y="35.5" text-anchor="middle" font-family="P3Mono" font-size="9.5" font-weight="700" fill="{C_CYAN_SOFT}">Info</text>
  <text x="112" y="36.5" font-family="P3SansSemi" font-size="13.5" font-weight="600" fill="{C_CYAN_SOFT}">{escape(cc['info_banner'])}</text>

  <!-- Left vertical scrollbar track (exact config_clean.png detail) -->
  <rect x="30" y="182" width="5" height="168" fill="{C_INK}"/>
  <rect x="30" y="182" width="5" height="20" fill="{C_WHITE}"/>

  <!-- Availability Toggles + Contact Channels -->
  {''.join(rows_svg)}

  <!-- Bottom Crisp White Footer Band + Giant Cropped CONFIG Watermark -->
  <rect x="0" y="394" width="{w}" height="82" fill="{C_WHITE}"/>
  <text x="6" y="472" font-family="P3Display" font-size="108" font-weight="800" font-style="italic" fill="#C4CCD8" letter-spacing="3">CONFIG</text>

  <!-- Right-aligned signature & Color Your Night nod -->
  <line x1="560" y1="438" x2="880" y2="438" stroke="{C_NAVY}" stroke-width="1.2" stroke-opacity="0.35"/>
  <text x="880" y="430" text-anchor="end" font-family="P3SansBoldIt" font-size="13.5" font-weight="700" font-style="italic" fill="{C_INK}">Select a channel below to connect</text>
  <text x="880" y="456" text-anchor="end" font-family="P3Mono" font-size="10.5" font-weight="700" fill="{C_BLUE}">♫ {escape(p['now_playing'])}</text>
</svg>
"""


# =============================================================================
# MODULAR CLICKABLE P3R COMMAND BUTTONS (Nav, Projects, Contact)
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
  <style>{font_css}</style>
  <polygon points="10,2 {width-2},2 {width-10},{height-2} 2,{height-2}" fill="{C_RED}"/>
  <polygon points="10,4 {width-6},4 {width-13},{height-3} 4,{height-3}" fill="{C_WHITE}"/>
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

    # 1. Main 6 Menu Screen SVGs
    outputs = {
        OUT_DIR / "01_hero_main_menu.svg": build_hero_main_menu(cfg, now_local, phase, phase_label),
        OUT_DIR / "02_equip_stack.svg": build_equip_stack(cfg),
        OUT_DIR / "03_skill_languages.svg": build_skill_languages(cfg),
        OUT_DIR / "04_projects_social_link.svg": build_projects_social_link(cfg),
        OUT_DIR / "05_github_stats_triangle.svg": build_github_stats_triangle(cfg, stats, now_utc),
        OUT_DIR / "06_config_contact.svg": build_config_contact(cfg),
    }

    # 2. Clickable Hero Menu Nav Buttons (5 x 172px ≈ 880px row)
    nav_prefixes = ["01", "02", "03", "04", "05"]
    for i, item in enumerate(cfg["hero_menu"][:5]):
        outputs[BTN_DIR / f"nav_{item['id']}.svg"] = build_command_button(
            nav_prefixes[i], item["label"], width=172, height=38, active=bool(item.get("active"))
        )

    # 3. Clickable Featured Project Launch Buttons (5 x 172px ≈ 880px row)
    for idx, proj in enumerate(cfg["projects"][:5]):
        slug = re.sub(r"[^a-z0-9]+", "_", proj["name"].lower()).strip("_")
        short_lbl = proj["name"].replace("AWS Cloud VPC", "AWS VPC").upper()
        if len(short_lbl) > 11:
            short_lbl = short_lbl[:10]
        outputs[BTN_DIR / f"proj_{idx}_{slug}.svg"] = build_command_button(
            proj["numeral"], f"{short_lbl} ↗", width=172, height=38, active=bool(proj.get("active"))
        )

    # 4. Clickable Contact Command Buttons (4 x 214px ≈ 880px row)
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
