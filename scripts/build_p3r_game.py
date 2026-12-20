#!/usr/bin/env python3
"""
Persona 3 Reload In-Game UI & Anime Character Asset Builder for Inf-R GitHub README.

Generates crisp, GitHub-safe animated SVGs (CSS @keyframes + embedded high-res
Persona 3 Reload anime character illustrations) inspired directly by Persona 3 Reload's
iconic in-game menus (Monorail Hero, Underwater Command Menu, LIST Menu, STATUS Screen,
Social Stats Triangle, Auto-Scanning Skill Loadout, and Operation Cut-In Cards).

Usage:
    python scripts/build_p3r_game.py
"""

from __future__ import annotations

import base64
import io
import math
from html import escape
from pathlib import Path
from PIL import Image, ImageOps

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT_DIR / "assets" / "p3r_game"
RAW_DIR = OUT_DIR / "raw"

# Authentic Persona 3 Reload Vibrant Game-UI Palette
BG_ROYAL = "#091845"
SURFACE_NAVY = "#0c1f57"
SURFACE_DARK = "#071233"
COBALT = "#0047d4"
OCEAN_BLUE = "#0088ff"
ICE_CYAN = "#9ef6ff"
CYAN_BRIGHT = "#5ce8ff"
WHITE = "#ffffff"
INK_DARK = "#061029"
CRIMSON = "#e61938"       # Iconic P3R active slash highlight (like SHUTDOWN / active party bar)
TEXT_PRIMARY = "#f5fbff"
TEXT_SECONDARY = "#b8dcff"
TEXT_MUTED = "#7aa4d6"

MONO = "ui-monospace, 'SFMono-Regular', 'JetBrains Mono', 'Cascadia Code', Consolas, monospace"
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif"


def save_svg(filename: str, content: str) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / filename
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print(f"  [svg] {path.name:26s} ({path.stat().st_size / 1024:6.1f} KB)")


def encode_cropped_jpeg(
    raw_name: str,
    target_w: int,
    target_h: int,
    centering: tuple[float, float] = (0.5, 0.5),
    quality: int = 84,
) -> str:
    """Crop & optimize raw anime art into a compact base64 JPEG data URI for SVG embedding."""
    src = RAW_DIR / raw_name
    if not src.exists():
        raise FileNotFoundError(f"Missing raw illustration: {src}")
    with Image.open(src) as im:
        im = im.convert("RGB")
        fitted = ImageOps.fit(
            im,
            (target_w, target_h),
            method=Image.Resampling.LANCZOS,
            centering=centering,
        )
        buf = io.BytesIO()
        fitted.save(buf, format="JPEG", quality=quality, optimize=True, progressive=True)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"


# ---------------------------------------------------------------------------
# 1. SCREEN 1 — Hero Banner: Sunlit Monorail Character + Glass Title + MP3 Pill
#    (Inspired directly by Persona Quickshell hero frame)
# ---------------------------------------------------------------------------
def build_hero_monorail() -> None:
    w, h = 900, 440
    img_uri = encode_cropped_jpeg("hero_train.jpg", w, h, centering=(0.48, 0.48), quality=85)

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Inf-R — Persona 3 Reload Monorail Hero Banner">
  <title>Inf-R — Backend &amp; Distributed Systems Engineer</title>
  <style>
    .eq1 {{ transform-box: fill-box; transform-origin: center bottom; animation: eqA 0.75s ease-in-out infinite alternate; }}
    .eq2 {{ transform-box: fill-box; transform-origin: center bottom; animation: eqB 0.60s ease-in-out infinite alternate; }}
    .eq3 {{ transform-box: fill-box; transform-origin: center bottom; animation: eqC 0.85s ease-in-out infinite alternate; }}
    .eq4 {{ transform-box: fill-box; transform-origin: center bottom; animation: eqB 0.70s ease-in-out 0.2s infinite alternate; }}
    @keyframes eqA {{ from {{ transform: scaleY(0.35); }} to {{ transform: scaleY(1.0); }} }}
    @keyframes eqB {{ from {{ transform: scaleY(0.25); }} to {{ transform: scaleY(0.95); }} }}
    @keyframes eqC {{ from {{ transform: scaleY(0.45); }} to {{ transform: scaleY(1.0); }} }}
    .moon-glow {{ animation: mglow 2.6s ease-in-out infinite; }}
    @keyframes mglow {{ 0%, 100% {{ opacity: 0.72; }} 50% {{ opacity: 1.0; }} }}
    .glint {{ animation: hglint 6.5s ease-in-out infinite; }}
    @keyframes hglint {{
      0%, 70% {{ transform: translateX(-140px); opacity: 0; }}
      78% {{ opacity: 0.55; }}
      96% {{ transform: translateX({w + 140}px); opacity: 0.55; }}
      100% {{ transform: translateX({w + 140}px); opacity: 0; }}
    }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <clipPath id="heroClip">
      <rect x="0" y="0" width="{w}" height="{h}" rx="8"/>
    </clipPath>
    <linearGradient id="heroBotFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#041236" stop-opacity="0"/>
      <stop offset="100%" stop-color="#041236" stop-opacity="0.78"/>
    </linearGradient>
    <linearGradient id="heroTopFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#041236" stop-opacity="0.52"/>
      <stop offset="100%" stop-color="#041236" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#heroClip)">
    <!-- Full-bleed Persona 3 Monorail Anime Illustration -->
    <image href="{img_uri}" x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>

    <!-- Translucent Giant Glass Typography in the Sunlit Window (like 15 | 06 in P3 Quickshell) -->
    <text x="128" y="138" font-family="{SANS}" font-size="78" font-weight="900" font-style="italic" fill="#0052cc" fill-opacity="0.34" stroke="{WHITE}" stroke-opacity="0.48" stroke-width="1.2" letter-spacing="4">Inf-R</text>
    <text x="488" y="136" font-family="{SANS}" font-size="66" font-weight="900" font-style="italic" fill="#0052cc" fill-opacity="0.28" stroke="{WHITE}" stroke-opacity="0.38" stroke-width="1" letter-spacing="3">00:00</text>

    <!-- Subtle top & bottom framing scrims -->
    <rect x="0" y="0" width="{w}" height="68" fill="url(#heroTopFade)"/>
    <rect x="0" y="{h - 92}" width="{w}" height="92" fill="url(#heroBotFade)"/>

    <!-- Subtle sunlit diagonal shimmer -->
    <g class="glint">
      <polygon points="0,0 70,0 -20,{h} -90,{h}" fill="{WHITE}" fill-opacity="0.14"/>
    </g>

    <!-- Top-Left S.E.E.S. Slanted Persona 3 Title Ribbon -->
    <polygon points="0,0 264,0 246,34 0,34" fill="{INK_DARK}" fill-opacity="0.88"/>
    <polygon points="264,0 274,0 256,34 246,34" fill="{ICE_CYAN}"/>
    <polygon points="274,0 280,0 262,34 256,34" fill="{CRIMSON}"/>
    <text x="18" y="22" font-family="{MONO}" font-size="12" font-weight="700" fill="{WHITE}" letter-spacing="2.0">S.E.E.S. // Inf-R</text>

    <!-- Top-Right Persona 3 Moon Phase / Day HUD -->
    <polygon points="{w - 238},0 {w},0 {w},34 {w - 256},34" fill="{INK_DARK}" fill-opacity="0.88"/>
    <polygon points="{w - 248},0 {w - 238},0 {w - 256},34 {w - 266},34" fill="{OCEAN_BLUE}"/>
    <circle cx="{w - 220}" cy="17" r="6.5" fill="#e6ff75" class="moon-glow"/>
    <text x="{w - 204}" y="21.5" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{ICE_CYAN}" letter-spacing="1.4">FULL MOON · DARK HOUR</text>

    <!-- Bottom-Left Iconic White Slanted Persona 3 MP3 Player Pill -->
    <g transform="translate(22, {h - 62})">
      <!-- Angled stark-white capsule -->
      <polygon points="14,0 388,0 374,40 0,40" fill="{WHITE}" fill-opacity="0.96"/>
      <polygon points="388,0 398,0 384,40 374,40" fill="{OCEAN_BLUE}"/>
      <!-- Cobalt audio icon badge -->
      <circle cx="30" cy="20" r="12" fill="{COBALT}"/>
      <!-- Animated equalizer bars -->
      <rect x="23" y="14" width="2.8" height="12" rx="1" fill="{ICE_CYAN}" class="eq1"/>
      <rect x="27.2" y="12" width="2.8" height="14" rx="1" fill="{WHITE}" class="eq2"/>
      <rect x="31.4" y="15" width="2.8" height="11" rx="1" fill="{ICE_CYAN}" class="eq3"/>
      <rect x="35.6" y="13" width="2.8" height="13" rx="1" fill="{WHITE}" class="eq4"/>

      <text x="52" y="17" font-family="{SANS}" font-size="11.5" font-weight="800" fill="{INK_DARK}" letter-spacing="0.4">Color Your Night  —  Inf-R</text>
      <text x="52" y="31.5" font-family="{MONO}" font-size="9.8" font-weight="700" fill="{COBALT}">Backend &amp; Distributed Systems · Go · Cloud</text>
    </g>

    <!-- Bottom-Right Slanted Port Island Line Tag -->
    <polygon points="{w - 246},{h - 36} {w},{h - 36} {w},{h} {w - 264},{h}" fill="{COBALT}" fill-opacity="0.92"/>
    <polygon points="{w - 254},{h - 36} {w - 246},{h - 36} {w - 264},{h} {w - 272},{h}" fill="{ICE_CYAN}"/>
    <text x="{w - 18}" y="{h - 14}" text-anchor="end" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{WHITE}" letter-spacing="1.4">PORT ISLAND LINE · READY</text>
  </g>

  <!-- Crisp outer border -->
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="8" fill="none" stroke="{OCEAN_BLUE}" stroke-opacity="0.85" stroke-width="1.5"/>
</svg>
"""
    save_svg("hero_monorail.svg", svg)


# ---------------------------------------------------------------------------
# 2. SCREEN 2 — Underwater Main Menu Visual (Upside-Down Character + Bold P3R Menu)
#    (Inspired directly by p3ref_extra_0.png — SHUTDOWN / RESTART / LOGOUT)
# ---------------------------------------------------------------------------
def build_menu_dive() -> None:
    w, h = 900, 356
    img_uri = encode_cropped_jpeg("menu_underwater.jpg", w, h, centering=(0.35, 0.50), quality=85)

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Persona 3 Reload Underwater Command Menu — Inf-R">
  <title>Persona 3 Reload Underwater Command Menu — Inf-R</title>
  <style>
    .b1 {{ animation: rise 5.6s linear infinite; }}
    .b2 {{ animation: rise 7.2s linear 1.5s infinite; }}
    .b3 {{ animation: rise 6.4s linear 3.1s infinite; }}
    .b4 {{ animation: rise 8.0s linear 0.7s infinite; }}
    @keyframes rise {{
      0% {{ transform: translateY(30px); opacity: 0; }}
      15% {{ opacity: 0.75; }}
      85% {{ opacity: 0.75; }}
      100% {{ transform: translateY(-280px); opacity: 0; }}
    }}
    .hero-slash {{ transform-box: fill-box; transform-origin: center; animation: slashPulse 2.8s ease-in-out infinite; }}
    @keyframes slashPulse {{ 0%, 100% {{ transform: scale(1.0); }} 50% {{ transform: scale(1.025); }} }}
    .hint {{ animation: hintBlink 1.8s ease-in-out infinite; }}
    @keyframes hintBlink {{ 0%, 100% {{ opacity: 0.55; }} 50% {{ opacity: 1.0; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <clipPath id="diveClip">
      <rect x="0" y="0" width="{w}" height="{h}" rx="8"/>
    </clipPath>
    <linearGradient id="rightTint" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#002b99" stop-opacity="0"/>
      <stop offset="45%" stop-color="#002b99" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#001c70" stop-opacity="0.58"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#diveClip)">
    <!-- Stylized Upside-Down Underwater Protagonist Art -->
    <image href="{img_uri}" x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#rightTint)"/>

    <!-- Gently rising underwater air bubbles -->
    <circle cx="430" cy="310" r="5" fill="none" stroke="{ICE_CYAN}" stroke-width="1.5" class="b1"/>
    <circle cx="520" cy="330" r="3.5" fill="{ICE_CYAN}" fill-opacity="0.45" class="b2"/>
    <circle cx="790" cy="320" r="6" fill="none" stroke="{WHITE}" stroke-width="1.4" class="b3"/>
    <circle cx="670" cy="340" r="4" fill="{ICE_CYAN}" fill-opacity="0.35" class="b4"/>

    <!-- Stark white angular accent sweep at bottom-right -->
    <polygon points="620,{h} {w},{h - 68} {w},{h}" fill="{WHITE}" fill-opacity="0.12"/>

    <!-- Top-right subtle Persona 3 Reload Menu Label -->
    <text x="{w - 24}" y="24" text-anchor="end" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{ICE_CYAN}" letter-spacing="2.2">MAIN MENU // S.E.E.S. SYSTEM</text>

    <!-- Iconic Persona 3 Reload Active Jagged White Slash + Crimson/Black Headline (like SHUTDOWN) -->
    <g transform="translate(416, 62) rotate(-5)">
      <g class="hero-slash">
        <!-- Stark white jagged slash polygon -->
        <polygon points="0,24 406,0 374,56 14,50" fill="{WHITE}"/>
        <!-- Sharp crimson underline slash -->
        <polygon points="18,48 370,53 354,64 6,56" fill="{CRIMSON}"/>
        <!-- Bold italic split-contrast Persona 3 title -->
        <text x="26" y="42" font-family="{SANS}" font-size="40" font-weight="900" font-style="italic" fill="{INK_DARK}" letter-spacing="2">Inf-R</text>
        <text x="156" y="42" font-family="{SANS}" font-size="40" font-weight="900" font-style="italic" fill="{CRIMSON}" letter-spacing="2">SYSTEM</text>
      </g>
    </g>

    <!-- Secondary Cascading Slanted Cyan Menu Items (like RESTART / LOGOUT) -->
    <g transform="translate(442, 166) rotate(-5)">
      <text x="3" y="3" font-family="{SANS}" font-size="32" font-weight="900" font-style="italic" fill="#001966" fill-opacity="0.75" letter-spacing="1.8">BACKEND &amp; GO</text>
      <text x="0" y="0" font-family="{SANS}" font-size="32" font-weight="900" font-style="italic" fill="{ICE_CYAN}" letter-spacing="1.8">BACKEND &amp; GO</text>
    </g>

    <g transform="translate(454, 218) rotate(-5)">
      <text x="3" y="3" font-family="{SANS}" font-size="29" font-weight="900" font-style="italic" fill="#001966" fill-opacity="0.75" letter-spacing="1.6">DISTRIBUTED PIPELINES</text>
      <text x="0" y="0" font-family="{SANS}" font-size="29" font-weight="900" font-style="italic" fill="#4cd8ff" letter-spacing="1.6">DISTRIBUTED PIPELINES</text>
    </g>

    <g transform="translate(466, 266) rotate(-5)">
      <text x="3" y="3" font-family="{SANS}" font-size="26" font-weight="900" font-style="italic" fill="#001966" fill-opacity="0.75" letter-spacing="1.5">CLOUD · MOBILE · TOOLS</text>
      <text x="0" y="0" font-family="{SANS}" font-size="26" font-weight="900" font-style="italic" fill="#28b8ff" letter-spacing="1.5">CLOUD · MOBILE · TOOLS</text>
    </g>

    <!-- Bottom Prompt -->
    <g class="hint">
      <polygon points="462,{h - 42} 848,{h - 42} 838,{h - 18} 452,{h - 18}" fill="{INK_DARK}" fill-opacity="0.72"/>
      <polygon points="452,{h - 42} 460,{h - 42} 450,{h - 18} 442,{h - 18}" fill="{ICE_CYAN}"/>
      <text x="650" y="{h - 26}" text-anchor="middle" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{ICE_CYAN}" letter-spacing="1.8">SELECT COMMAND FROM LIST BELOW  &#x25BC;</text>
    </g>
  </g>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="8" fill="none" stroke="{OCEAN_BLUE}" stroke-opacity="0.85" stroke-width="1.5"/>
</svg>
"""
    save_svg("menu_dive.svg", svg)


# ---------------------------------------------------------------------------
# 3. Clickable Persona 3 Reload LIST Navigation Buttons
#    (Inspired directly by p3ref_1.png — Roman Numeral + Ice-Cyan Ribbon + RANK!)
# ---------------------------------------------------------------------------
def make_p3_list_button(
    filename: str,
    roman: str,
    title: str,
    subtitle: str,
    rank: str,
    active: bool = False,
    delay: float = 0.0,
) -> None:
    w, h = 540, 66
    clip_id = f"lclip-{filename.replace('.', '-')}"

    if active:
        # Highlighted Ice-Cyan Bar with bold dark navy text + crimson RANK stamp (exact Stats RANK 3 style!)
        num_bg = INK_DARK
        num_fg = WHITE
        bar_bg = ICE_CYAN
        bar_fg = INK_DARK
        sub_bg = INK_DARK
        sub_fg = ICE_CYAN
        rank_lbl_col = CRIMSON
        rank_num_col = INK_DARK
        stroke_col = WHITE
    else:
        # Royal Cobalt Bar with crisp ice-cyan lower highlight ribbon (exact Network / Bluetooth style!)
        num_bg = SURFACE_NAVY
        num_fg = ICE_CYAN
        bar_bg = "#132c75"
        bar_fg = WHITE
        sub_bg = ICE_CYAN
        sub_fg = INK_DARK
        rank_lbl_col = ICE_CYAN
        rank_num_col = WHITE
        stroke_col = OCEAN_BLUE

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(roman)} {escape(title)} — {escape(subtitle)}">
  <title>{escape(title)} — {escape(subtitle)}</title>
  <style>
    .shine {{ animation: lshine 4.8s ease-in-out {delay:.2f}s infinite; }}
    @keyframes lshine {{
      0%, 58% {{ transform: translateX(-110px); opacity: 0; }}
      66% {{ opacity: 0.9; }}
      90% {{ transform: translateX({w + 110}px); opacity: 0.9; }}
      100% {{ transform: translateX({w + 110}px); opacity: 0; }}
    }}
    .arrow {{ animation: nudge 1.4s steps(2) infinite; }}
    @keyframes nudge {{ 50% {{ transform: translateX(4px); }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <clipPath id="{clip_id}">
      <polygon points="18,4 {w - 6},4 {w - 20},{h - 4} 4,{h - 4}"/>
    </clipPath>
  </defs>

  <!-- Subtle offset drop shadow -->
  <polygon points="22,7 {w - 2},7 {w - 16},{h - 1} 8,{h - 1}" fill="#02081c" fill-opacity="0.72"/>

  <!-- Main slanted container -->
  <polygon points="18,4 {w - 6},4 {w - 20},{h - 4} 4,{h - 4}" fill="{bar_bg}" stroke="{stroke_col}" stroke-width="1.4"/>

  <!-- Left Roman Numeral Box (exact P3R I / II / III / IV square) -->
  <polygon points="24,10 64,10 56,50 16,50" fill="{num_bg}" stroke="{WHITE}" stroke-width="1.5"/>
  <text x="40" y="36" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif" font-size="18" font-weight="700" fill="{num_fg}">{escape(roman)}</text>

  <!-- Bottom slanted subtitle ribbon -->
  <polygon points="68,42 {w - 26},42 {w - 32},58 62,58" fill="{sub_bg}"/>
  <text x="78" y="53.5" font-family="{MONO}" font-size="10.2" font-weight="700" fill="{sub_fg}" letter-spacing="0.8">{escape(subtitle)}</text>

  <!-- Animated kinetic light sweep -->
  <g clip-path="url(#{clip_id})">
    <g class="shine">
      <polygon points="0,4 36,4 16,{h - 4} -20,{h - 4}" fill="{WHITE}" fill-opacity="0.28"/>
    </g>
  </g>

  <!-- Title & RANK indicator -->
  <g class="arrow">
    <polygon points="74,21 82,26 74,31" fill="{CRIMSON if active else ICE_CYAN}"/>
  </g>
  <text x="90" y="33" font-family="{SANS}" font-size="20" font-weight="900" font-style="italic" fill="{bar_fg}" letter-spacing="1.0">{escape(title)}</text>

  <text x="{w - (98 if len(rank) >= 3 else 78)}" y="34" text-anchor="end" font-family="{MONO}" font-size="10.5" font-weight="800" fill="{rank_lbl_col}" letter-spacing="1.2">RANK</text>
  <text x="{w - 30}" y="36" text-anchor="end" font-family="{SANS}" font-size="22" font-weight="900" font-style="italic" fill="{rank_num_col}">{escape(rank)}</text>
</svg>
"""
    save_svg(filename, svg)


# ---------------------------------------------------------------------------
# 4. SCREEN 3 — STATUS & 01 ENGINEER STATS (Combines p3ref_1 + p3ref_extra_3!)
# ---------------------------------------------------------------------------
def build_status_screen() -> None:
    w, h = 900, 420
    img_uri = encode_cropped_jpeg("status_portrait.jpg", w, h, centering=(0.62, 0.45), quality=85)

    stats_rows = [
        ("NAME", "Inf-R", WHITE),
        ("CLASS", "Backend & Distributed Systems", WHITE),
        ("CORE", "Go · TypeScript · PostgreSQL · Redis", WHITE),
        ("CLOUD", "Docker · K8s HPA · AWS · OpenTel", WHITE),
        ("BASE", "Indonesia (UTC+7)", WHITE),
        ("STATUS", "OPEN FOR OPPORTUNITIES", ICE_CYAN),
    ]

    rows_svg = []
    for idx, (k, v, val_col) in enumerate(stats_rows):
        ry = 98 + idx * 41
        pill_w = int(len(v) * 7.2 + 28)
        pill_w = min(pill_w, 304)
        rows_svg.append(
            f"""  <g transform="translate(46, {ry})">
    <text x="0" y="16" font-family="{MONO}" font-size="11" font-weight="800" fill="{ICE_CYAN}" letter-spacing="1.2">{escape(k)}</text>
    <!-- Slanted ice-cyan / white stat pill (exact p3ref_1.png OS/CPU/RAM style) -->
    <polygon points="84,1 {84 + pill_w},1 {84 + pill_w - 8},23 76,23" fill="{ICE_CYAN if k == 'STATUS' else WHITE}" fill-opacity="{0.95 if k == 'STATUS' else 0.92}"/>
    <text x="94" y="16" font-family="{MONO}" font-size="11" font-weight="800" fill="{INK_DARK}">{escape(v)}</text>
    <line x1="0" y1="30" x2="394" y2="30" stroke="{OCEAN_BLUE}" stroke-opacity="0.35" stroke-width="1"/>
  </g>"""
        )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Persona 3 Reload 01 Engineer Stats — Inf-R">
  <title>01 Engineer Stats — Inf-R</title>
  <style>
    .ring {{ transform-box: fill-box; transform-origin: center; animation: spinRing 44s linear infinite; }}
    @keyframes spinRing {{ to {{ transform: rotate(360deg); }} }}
    .pulse {{ animation: spulse 2.2s ease-in-out infinite; }}
    @keyframes spulse {{ 0%, 100% {{ opacity: 0.6; }} 50% {{ opacity: 1.0; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <clipPath id="stClip">
      <rect x="0" y="0" width="{w}" height="{h}" rx="8"/>
    </clipPath>
    <linearGradient id="leftScrim" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#051038" stop-opacity="0.72"/>
      <stop offset="52%" stop-color="#051038" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#051038" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#stClip)">
    <!-- Full-bleed Persona 3 STATUS Screen Character Portrait -->
    <image href="{img_uri}" x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>

    <!-- Giant Translucent Slowly Rotating Persona 3 STATUS Wheel behind character (like p3ref_extra_3.png) -->
    <g transform="translate(655, 178)">
      <g class="ring" opacity="0.24">
        <circle cx="0" cy="0" r="158" fill="none" stroke="{WHITE}" stroke-width="26" stroke-dasharray="62 18 140 18"/>
        <circle cx="0" cy="0" r="126" fill="none" stroke="{ICE_CYAN}" stroke-width="3" stroke-dasharray="14 10"/>
        <circle cx="0" cy="0" r="184" fill="none" stroke="{WHITE}" stroke-width="2" stroke-dasharray="4 12"/>
      </g>
    </g>

    <!-- Soft left readability scrim -->
    <rect x="0" y="0" width="520" height="{h}" fill="url(#leftScrim)"/>

    <!-- Left Slanted Persona 3 Reload "01 Engineer Stats" Window (exact p3ref_1.png style!) -->
    <!-- Translucent deep royal-navy slanted card -->
    <polygon points="36,24 468,24 446,396 14,396" fill="#08174d" fill-opacity="0.90" stroke="{OCEAN_BLUE}" stroke-width="1.5"/>
    <!-- Bright Ice-Cyan Slanted Header Bar -->
    <polygon points="36,24 468,24 463,68 31,68" fill="{ICE_CYAN}"/>
    <polygon points="36,24 88,24 83,68 31,68" fill="{WHITE}"/>
    <text x="58" y="54" text-anchor="middle" font-family="{SANS}" font-size="24" font-weight="900" font-style="italic" fill="{COBALT}">01</text>
    <text x="98" y="53" font-family="{SANS}" font-size="20" font-weight="900" font-style="italic" fill="{INK_DARK}" letter-spacing="0.8">Engineer Stats</text>

    <!-- Pulsing status indicator on header right -->
    <circle cx="446" cy="46" r="5" fill="{CRIMSON}" class="pulse"/>

    <!-- Stat Rows -->
    {''.join(rows_svg)}

    <!-- Bottom Current Quest Bar inside panel -->
    <polygon points="36,348 438,348 432,380 30,380" fill="{INK_DARK}" fill-opacity="0.92"/>
    <polygon points="36,348 110,348 104,380 30,380" fill="{CRIMSON}"/>
    <text x="69" y="368" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="800" fill="{WHITE}" letter-spacing="1.0">QUEST</text>
    <text x="118" y="368" font-family="{SANS}" font-size="11.5" font-weight="600" fill="{ICE_CYAN}">Go microservices, Kafka/gRPC &amp; cloud infra</text>

    <!-- Bottom-Right Character Nameplate -->
    <polygon points="{w - 220},{h - 46} {w},{h - 46} {w},{h} {w - 240},{h}" fill="{INK_DARK}" fill-opacity="0.90"/>
    <polygon points="{w - 228},{h - 46} {w - 220},{h - 46} {w - 240},{h} {w - 248},{h}" fill="{CRIMSON}"/>
    <text x="{w - 18}" y="{h - 26}" text-anchor="end" font-family="{SANS}" font-size="15" font-weight="900" font-style="italic" fill="{WHITE}" letter-spacing="1.2">Inf-R // LEADER</text>
    <text x="{w - 18}" y="{h - 10}" text-anchor="end" font-family="{MONO}" font-size="9.5" fill="{ICE_CYAN}" letter-spacing="1.4">S.E.E.S. · LV.MAX</text>
  </g>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="8" fill="none" stroke="{OCEAN_BLUE}" stroke-opacity="0.85" stroke-width="1.5"/>
</svg>
"""
    save_svg("status_screen.svg", svg)


# ---------------------------------------------------------------------------
# 5. Vibrant Persona 3 Reload Section Headers
# ---------------------------------------------------------------------------
def make_section_header(filename: str, roman: str, title: str, tag: str) -> None:
    w, h = 900, 48
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
  <title>{escape(title)}</title>
  <style>
    .dot {{ animation: dpulse 2.2s ease-in-out infinite; }}
    @keyframes dpulse {{ 0%, 100% {{ opacity: 0.5; }} 50% {{ opacity: 1.0; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="hr-{roman}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{ICE_CYAN}"/>
      <stop offset="38%" stop-color="{OCEAN_BLUE}"/>
      <stop offset="100%" stop-color="{COBALT}" stop-opacity="0.12"/>
    </linearGradient>
  </defs>

  <!-- Stark-white slanted Roman Numeral block + Crimson slash -->
  <polygon points="10,6 54,6 44,32 0,32" fill="{WHITE}"/>
  <polygon points="56,6 63,6 53,32 46,32" fill="{CRIMSON}"/>
  <text x="27" y="25" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif" font-size="16" font-weight="700" fill="{INK_DARK}">{escape(roman)}</text>

  <!-- Bold italic Persona 3 heading -->
  <text x="78" y="26" font-family="{SANS}" font-size="19" font-weight="900" font-style="italic" fill="{WHITE}" letter-spacing="2.2">{escape(title)}</text>

  <!-- Right-aligned slanted tag -->
  <circle cx="{w - 196}" cy="19" r="3.5" fill="{ICE_CYAN}" class="dot"/>
  <text x="{w - 6}" y="23" text-anchor="end" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{ICE_CYAN}" letter-spacing="1.6">{escape(tag)}</text>

  <!-- Sharp ice-cyan / cobalt architectural rule -->
  <line x1="0" y1="40" x2="{w - 4}" y2="40" stroke="url(#hr-{roman})" stroke-width="2"/>
  <polygon points="0,37 46,37 40,43 0,43" fill="{ICE_CYAN}"/>
</svg>
"""
    save_svg(filename, svg)


# ---------------------------------------------------------------------------
# 6. Persona 3 Reload Social Stats Triangle + Slanted HP/SP Parameter Bars
# ---------------------------------------------------------------------------
def build_social_stats() -> None:
    w, h = 900, 270
    cx, cy = 154, 150
    max_r = 76
    angles_deg = [-90, 30, 150]
    vals = [0.95, 0.86, 0.82]

    def pt(angle_deg: float, radius: float) -> tuple[float, float]:
        rad = math.radians(angle_deg)
        return (cx + radius * math.cos(rad), cy + radius * math.sin(rad))

    def tri_points(scales: list[float]) -> str:
        return " ".join(f"{pt(a, max_r * s)[0]:.1f},{pt(a, max_r * s)[1]:.1f}" for a, s in zip(angles_deg, scales))

    ring_100 = tri_points([1.0, 1.0, 1.0])
    ring_66 = tri_points([0.66, 0.66, 0.66])
    ring_33 = tri_points([0.33, 0.33, 0.33])
    stat_poly = tri_points(vals)
    stat_nodes = [pt(a, max_r * v) for a, v in zip(angles_deg, vals)]
    outer_nodes = [pt(a, max_r) for a in angles_deg]

    pillars = [
        ("Backend & Distributed Systems", "Go · Gin · gRPC · Redpanda · Redis Lua · Postgres", 95, "RANK MAX", 0.0),
        ("Cloud, DevOps & Observability", "Distroless Docker · K8s HPA · AWS · OTel · CI/CD", 86, "RANK 06", 0.22),
        ("Realtime Mobile Engineering", "React Native Expo · Strict TS · Supabase · SQLite", 82, "RANK 05", 0.44),
        ("Desktop & Browser Tooling", "Electron · Node.js · Chrome MV3 · Multi-Segment", 78, "RANK 05", 0.66),
    ]

    bar_x = 340
    bar_w = 456
    bars_svg = []
    for i, (name, sub, pct, rank, delay) in enumerate(pillars):
        y = 32 + i * 57
        fill_w = int(bar_w * (pct / 100.0))
        cid = f"p3bar-{i}"
        bars_svg.append(
            f"""  <g transform="translate(0, {y})">
    <text x="{bar_x}" y="12" font-family="{SANS}" font-size="14" font-weight="800" font-style="italic" fill="{WHITE}">{escape(name)}</text>
    <text x="{bar_x + bar_w + 78}" y="12" text-anchor="end" font-family="{MONO}" font-size="11" font-weight="800" fill="{ICE_CYAN}">{rank}</text>
    <text x="{bar_x}" y="27" font-family="{MONO}" font-size="9.8" fill="{TEXT_SECONDARY}">{escape(sub)}</text>

    <polygon points="{bar_x + 7},34 {bar_x + bar_w + 7},34 {bar_x + bar_w},47 {bar_x},47" fill="{INK_DARK}" stroke="{OCEAN_BLUE}" stroke-opacity="0.7" stroke-width="1"/>
    <clipPath id="{cid}">
      <polygon points="{bar_x + 8},35 {bar_x + fill_w + 6},35 {bar_x + fill_w - 1},46 {bar_x + 1},46"/>
    </clipPath>
    <g clip-path="url(#{cid})">
      <rect x="{bar_x}" y="34" width="{fill_w + 10}" height="13" fill="url(#barP3)" class="grow" style="animation-delay:{delay:.2f}s"/>
      <g class="glint" style="animation-delay:{delay + 0.6:.2f}s">
        <polygon points="{bar_x - 36},34 {bar_x - 12},34 {bar_x - 20},47 {bar_x - 44},47" fill="{WHITE}" fill-opacity="0.52"/>
      </g>
    </g>
    <text x="{bar_x + bar_w + 78}" y="44.5" text-anchor="end" font-family="{MONO}" font-size="11.5" font-weight="800" fill="{WHITE}">{pct}%</text>
  </g>"""
        )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Persona 3 Reload Social Stats Triangle and Parameter Bars">
  <title>Persona 3 Reload Social Stats &amp; Parameter Bars</title>
  <style>
    .grow {{ transform-box: fill-box; transform-origin: 0 50%; animation: grow 1.1s ease-out backwards; }}
    @keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
    .glint {{ animation: glint 3.6s ease-in-out infinite; }}
    @keyframes glint {{
      0%, 45% {{ transform: translateX(0); opacity: 0; }}
      55% {{ opacity: 1; }}
      90% {{ transform: translateX({bar_w + 65}px); opacity: 1; }}
      100% {{ transform: translateX({bar_w + 65}px); opacity: 0; }}
    }}
    .rfill {{ animation: rpulse 2.8s ease-in-out infinite; }}
    @keyframes rpulse {{ 0%, 100% {{ fill-opacity: 0.34; }} 50% {{ fill-opacity: 0.54; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="bgP3" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0d2366"/>
      <stop offset="100%" stop-color="{BG_ROYAL}"/>
    </linearGradient>
    <linearGradient id="barP3" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{COBALT}"/>
      <stop offset="55%" stop-color="{OCEAN_BLUE}"/>
      <stop offset="100%" stop-color="{ICE_CYAN}"/>
    </linearGradient>
  </defs>

  <rect x="0" y="0" width="{w}" height="{h}" rx="6" fill="url(#bgP3)" stroke="{OCEAN_BLUE}" stroke-width="1.4"/>
  <!-- Diagonal bright white-cyan graphic sweep in background -->
  <polygon points="0,0 218,0 202,30 0,30" fill="{ICE_CYAN}"/>
  <polygon points="218,0 226,0 210,30 202,30" fill="{CRIMSON}"/>
  <text x="16" y="20" font-family="{SANS}" font-size="13" font-weight="900" font-style="italic" fill="{INK_DARK}" letter-spacing="1.4">SOCIAL STATS // P3R</text>

  <!-- 3-Axis Luminous Social Stats Triangle -->
  <polygon points="{ring_100}" fill="{INK_DARK}" fill-opacity="0.55" stroke="{OCEAN_BLUE}" stroke-width="1.3"/>
  <polygon points="{ring_66}" fill="none" stroke="{ICE_CYAN}" stroke-opacity="0.35" stroke-width="1" stroke-dasharray="3,3"/>
  <polygon points="{ring_33}" fill="none" stroke="{ICE_CYAN}" stroke-opacity="0.25" stroke-width="1" stroke-dasharray="2,3"/>
  <line x1="{cx}" y1="{cy}" x2="{outer_nodes[0][0]:.1f}" y2="{outer_nodes[0][1]:.1f}" stroke="{OCEAN_BLUE}" stroke-opacity="0.5" stroke-width="1"/>
  <line x1="{cx}" y1="{cy}" x2="{outer_nodes[1][0]:.1f}" y2="{outer_nodes[1][1]:.1f}" stroke="{OCEAN_BLUE}" stroke-opacity="0.5" stroke-width="1"/>
  <line x1="{cx}" y1="{cy}" x2="{outer_nodes[2][0]:.1f}" y2="{outer_nodes[2][1]:.1f}" stroke="{OCEAN_BLUE}" stroke-opacity="0.5" stroke-width="1"/>

  <polygon points="{stat_poly}" fill="{ICE_CYAN}" stroke="{WHITE}" stroke-width="2.2" class="rfill"/>
  <circle cx="{stat_nodes[0][0]:.1f}" cy="{stat_nodes[0][1]:.1f}" r="4.5" fill="{WHITE}"/>
  <circle cx="{stat_nodes[1][0]:.1f}" cy="{stat_nodes[1][1]:.1f}" r="4" fill="{ICE_CYAN}"/>
  <circle cx="{stat_nodes[2][0]:.1f}" cy="{stat_nodes[2][1]:.1f}" r="4" fill="{ICE_CYAN}"/>

  <text x="{cx}" y="{cy - max_r - 20}" text-anchor="middle" font-family="{SANS}" font-size="11.5" font-weight="900" font-style="italic" fill="{ICE_CYAN}" letter-spacing="1.4">SYSTEMS</text>
  <text x="{cx}" y="{cy - max_r - 7}" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{WHITE}">MAX · 95</text>

  <text x="{outer_nodes[1][0] + 10:.1f}" y="{outer_nodes[1][1] + 18:.1f}" text-anchor="middle" font-family="{SANS}" font-size="11.5" font-weight="900" font-style="italic" fill="{ICE_CYAN}" letter-spacing="1.2">INFRA</text>
  <text x="{outer_nodes[1][0] + 10:.1f}" y="{outer_nodes[1][1] + 31:.1f}" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{WHITE}">LV.6 · 86</text>

  <text x="{outer_nodes[2][0] - 8:.1f}" y="{outer_nodes[2][1] + 18:.1f}" text-anchor="middle" font-family="{SANS}" font-size="11.5" font-weight="900" font-style="italic" fill="{ICE_CYAN}" letter-spacing="1.2">PRODUCT</text>
  <text x="{outer_nodes[2][0] - 8:.1f}" y="{outer_nodes[2][1] + 31:.1f}" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{WHITE}">LV.5 · 82</text>

  <!-- Crisp slanted white divider -->
  <line x1="318" y1="22" x2="302" y2="{h - 22}" stroke="{ICE_CYAN}" stroke-opacity="0.45" stroke-width="1.5"/>

  {''.join(bars_svg)}
</svg>
"""
    save_svg("levels.svg", svg)


# ---------------------------------------------------------------------------
# 7. Persona 3 Reload Living Auto-Scanning Skill Loadout (28 Slots + .sel Reticle)
# ---------------------------------------------------------------------------
def build_skill_loadout() -> None:
    w = 900
    cols, rows = 7, 4
    cell_w, cell_h = 114, 52
    gap_x, gap_y = 8, 10
    start_x, start_y = 27, 58
    h = start_y + rows * cell_h + (rows - 1) * gap_y + 24

    grid_items = [
        ("CORE", "Go"), ("CORE", "TypeScript"), ("CORE", "JavaScript"), ("CORE", "Python"), ("CORE", "SQL"), ("CORE", "Bash"), ("CORE", "Linux"),
        ("MESH", "Gin"), ("MESH", "gRPC"), ("MESH", "Protobuf"), ("MESH", "PostgreSQL"), ("MESH", "Redis Lua"), ("MESH", "Redpanda"), ("MESH", "Asynq"),
        ("CLOUD", "Docker"), ("CLOUD", "K8s HPA"), ("CLOUD", "AWS EC2"), ("CLOUD", "AWS VPC"), ("CLOUD", "AWS S3"), ("CLOUD", "OpenTel"), ("CLOUD", "Prometheus"),
        ("APPS", "React Native"), ("APPS", "Expo"), ("APPS", "Supabase"), ("APPS", "SQLite"), ("APPS", "Electron"), ("APPS", "Chrome MV3"), ("APPS", "CI / CD"),
    ]
    cat_cols = {"CORE": ICE_CYAN, "MESH": "#5caeff", "CLOUD": "#d9ff66", "APPS": WHITE}

    slots = []
    kf = []
    total = len(grid_items)
    for idx, (cat, name) in enumerate(grid_items):
        r, c = divmod(idx, cols)
        dx, dy = c * (cell_w + gap_x), r * (cell_h + gap_y)
        x, y = start_x + dx, start_y + dy
        kf.append(f"{(idx / total) * 100:.3f}%{{transform:translate({dx}px,{dy}px)}}")
        slots.append(
            f"""  <g transform="translate({x}, {y})">
    <polygon points="9,0 {cell_w},0 {cell_w},{cell_h - 9} {cell_w - 9},{cell_h} 0,{cell_h} 0,9" fill="{SURFACE_NAVY}" stroke="{OCEAN_BLUE}" stroke-opacity="0.55" stroke-width="1"/>
    <circle cx="13" cy="13" r="2.6" fill="{cat_cols[cat]}"/>
    <text x="22" y="16" font-family="{MONO}" font-size="8.5" font-weight="800" fill="{TEXT_MUTED}" letter-spacing="1.0">{cat}</text>
    <text x="{cell_w / 2}" y="37" text-anchor="middle" font-family="{MONO}" font-size="11.5" font-weight="800" fill="{WHITE}">{escape(name)}</text>
  </g>"""
        )

    sel_kf = "".join(kf) + "100%{transform:translate(0px,0px)}"

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Persona Skill Cards Loadout — 28 Technologies">
  <title>Persona Skill Cards Loadout — 28 Technologies</title>
  <style>
    .sel {{ animation: sel 28s steps(1) infinite; }}
    @keyframes sel {{{sel_kf}}}
    .scan-dot {{ animation: sd 1.5s ease-in-out infinite; }}
    @keyframes sd {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1.0; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="invBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0d2366"/>
      <stop offset="100%" stop-color="{BG_ROYAL}"/>
    </linearGradient>
  </defs>

  <rect x="0" y="0" width="{w}" height="{h}" rx="6" fill="url(#invBg)" stroke="{OCEAN_BLUE}" stroke-width="1.4"/>

  <!-- Slanted Ice-Cyan Header Ribbon + Crimson Slash -->
  <polygon points="0,0 264,0 248,32 0,32" fill="{ICE_CYAN}"/>
  <polygon points="264,0 272,0 256,32 248,32" fill="{CRIMSON}"/>
  <text x="16" y="21" font-family="{SANS}" font-size="13.5" font-weight="900" font-style="italic" fill="{INK_DARK}" letter-spacing="1.4">PERSONA // SKILL LOADOUT</text>

  <circle cx="{w - 200}" cy="17" r="4" fill="{ICE_CYAN}" class="scan-dot"/>
  <text x="{w - 188}" y="21" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{ICE_CYAN}" letter-spacing="1.2">28 EQUIPPED · AUTO-SCAN</text>

  {''.join(slots)}

  <!-- Living Auto-Scanning Ice-Cyan & Stark-White Reticle (.sel) -->
  <g transform="translate({start_x}, {start_y})">
    <g class="sel">
      <polygon points="9,0 {cell_w},0 {cell_w},{cell_h - 9} {cell_w - 9},{cell_h} 0,{cell_h} 0,9" fill="{ICE_CYAN}" fill-opacity="0.22" stroke="{WHITE}" stroke-width="2.2"/>
      <path d="M-2 11V-2H13 M{cell_w - 11} -2H{cell_w + 2}V11 M-2 {cell_h - 11}V{cell_h + 2}H11 M{cell_w - 13} {cell_h + 2}H{cell_w + 2}V{cell_h - 11}" fill="none" stroke="{CRIMSON}" stroke-width="2.2"/>
    </g>
  </g>
</svg>
"""
    save_svg("inventory.svg", svg)


# ---------------------------------------------------------------------------
# 8. Clickable Persona 3 Reload Operation Cards (p3ref_extra_3 + p3ref_1 aesthetic)
# ---------------------------------------------------------------------------
def make_operation_card(
    filename: str,
    op_code: str,
    category: str,
    title: str,
    repo_slug: str,
    line1: str,
    line2: str,
    highlight: str,
    tags: list[str],
    delay: float = 0.0,
) -> None:
    w, h = 450, 224
    pad = 4
    cw, ch = w - pad * 2, h - pad * 2
    clip_id = f"oc-{filename.replace('.', '-')}"

    pills = []
    px, py = pad + 20, pad + 144
    for tag in tags:
        pw = int(len(tag) * 6.5 + 18)
        pills.append(
            f'<polygon points="{px + 4},{py} {px + pw},{py} {px + pw - 4},{py + 22} {px},{py + 22}" fill="{INK_DARK}" stroke="{OCEAN_BLUE}" stroke-width="1"/>'
            f'<text x="{px + pw / 2}" y="{py + 14.5}" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="{ICE_CYAN}">{escape(tag)}</text>'
        )
        px += pw + 6

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(op_code)} {escape(title)}">
  <title>{escape(op_code)} — {escape(title)}</title>
  <style>
    .shine {{ animation: oshine 5.8s ease-in-out {delay:.2f}s infinite; }}
    @keyframes oshine {{
      0%, 66% {{ transform: translateX(-100px); opacity: 0; }}
      74% {{ opacity: 0.85; }}
      95% {{ transform: translateX({w + 100}px); opacity: 0.85; }}
      100% {{ transform: translateX({w + 100}px); opacity: 0; }}
    }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <clipPath id="{clip_id}">
      <rect x="{pad + 1}" y="{pad + 1}" width="{cw - 2}" height="{ch - 2}" rx="5"/>
    </clipPath>
    <linearGradient id="obg-{clip_id}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#112b78"/>
      <stop offset="100%" stop-color="{BG_ROYAL}"/>
    </linearGradient>
  </defs>

  <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" rx="5" fill="url(#obg-{clip_id})" stroke="{OCEAN_BLUE}" stroke-width="1.4"/>

  <g clip-path="url(#{clip_id})">
    <!-- Dramatic P3R white/blue diagonal water slash -->
    <polygon points="{w - 86},{pad} {w - 22},{pad} {w - 76},{h - pad} {w - 140},{h - pad}" fill="{WHITE}" fill-opacity="0.06"/>
    <!-- Animated white-cyan glint -->
    <g class="shine">
      <polygon points="0,{pad} 36,{pad} -16,{h - pad} -52,{h - pad}" fill="{WHITE}" fill-opacity="0.18"/>
    </g>
  </g>

  <!-- Stark-white slanted OP-XX badge + Crimson active slash + Ice-Cyan category bar -->
  <polygon points="{pad},{pad} {pad + 82},{pad} {pad + 72},{pad + 30} {pad},{pad + 30}" fill="{WHITE}"/>
  <polygon points="{pad + 82},{pad} {pad + 90},{pad} {pad + 80},{pad + 30} {pad + 72},{pad + 30}" fill="{CRIMSON}"/>
  <polygon points="{pad + 90},{pad} {w - pad},{pad} {w - pad},{pad + 30} {pad + 80},{pad + 30}" fill="{ICE_CYAN}" fill-opacity="0.16"/>
  <text x="{pad + 38}" y="{pad + 21}" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="900" font-style="italic" fill="{INK_DARK}" letter-spacing="1.0">{escape(op_code)}</text>
  <text x="{pad + 100}" y="{pad + 20}" font-family="{MONO}" font-size="10.5" font-weight="800" fill="{ICE_CYAN}" letter-spacing="1.4">{escape(category)}</text>

  <!-- Bold italic Persona 3 Project Title -->
  <text x="{pad + 20}" y="{pad + 64}" font-family="{SANS}" font-size="22" font-weight="900" font-style="italic" fill="{WHITE}">{escape(title)}</text>

  <text x="{pad + 20}" y="{pad + 87}" font-family="{SANS}" font-size="12" fill="{TEXT_SECONDARY}">{escape(line1)}</text>
  <text x="{pad + 20}" y="{pad + 104}" font-family="{SANS}" font-size="12" fill="{TEXT_SECONDARY}">{escape(line2)}</text>

  <!-- Ice-cyan metric proof -->
  <text x="{pad + 20}" y="{pad + 128}" font-family="{MONO}" font-size="10.5" font-weight="800" fill="{ICE_CYAN}">&#x25C6; {escape(highlight)}</text>

  {''.join(pills)}

  <!-- Footer bar -->
  <line x1="{pad + 20}" y1="{pad + 180}" x2="{w - pad - 20}" y2="{pad + 180}" stroke="{OCEAN_BLUE}" stroke-opacity="0.55" stroke-width="1"/>
  <text x="{pad + 20}" y="{pad + 199}" font-family="{MONO}" font-size="10" fill="{TEXT_MUTED}">github.com/Inf-R/{escape(repo_slug)}</text>
  <polygon points="{w - pad - 122},{pad + 185} {w - pad - 16},{pad + 185} {w - pad - 22},{pad + 204} {w - pad - 128},{pad + 204}" fill="{ICE_CYAN}"/>
  <text x="{w - pad - 72}" y="{pad + 198}" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="800" fill="{INK_DARK}">OPEN FILE &#x2197;</text>
</svg>
"""
    save_svg(filename, svg)


# ---------------------------------------------------------------------------
# 9. Compact Slanted Persona 3 Social Link Buttons & Footer
# ---------------------------------------------------------------------------
def make_social_button(filename: str, label: str, delay: float = 0.0) -> None:
    w, h = 210, 50
    clip_id = f"sb-{filename.replace('.', '-')}"
    poly = f"16,4 {w - 4},4 {w - 16},{h - 4} 4,{h - 4}"
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
  <title>{escape(label)}</title>
  <style>
    .shine {{ animation: ssh 4.4s ease-in-out {delay:.2f}s infinite; }}
    @keyframes ssh {{
      0%, 58% {{ transform: translateX(-80px); opacity: 0; }}
      66% {{ opacity: 0.9; }}
      90% {{ transform: translateX({w + 80}px); opacity: 0.9; }}
      100% {{ transform: translateX({w + 80}px); opacity: 0; }}
    }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <clipPath id="{clip_id}"><polygon points="{poly}"/></clipPath>
  </defs>
  <polygon points="19,7 {w - 1},7 {w - 13},{h - 1} 7,{h - 1}" fill="#02081c" fill-opacity="0.7"/>
  <polygon points="{poly}" fill="#112b78" stroke="{ICE_CYAN}" stroke-width="1.3"/>
  <polygon points="16,4 28,4 16,{h - 4} 4,{h - 4}" fill="{WHITE}"/>
  <polygon points="28,4 33,4 21,{h - 4} 16,{h - 4}" fill="{CRIMSON}"/>
  <g clip-path="url(#{clip_id})">
    <g class="shine">
      <polygon points="0,4 28,4 12,{h - 4} -16,{h - 4}" fill="{WHITE}" fill-opacity="0.26"/>
    </g>
  </g>
  <text x="{w / 2 + 8}" y="{h / 2 + 5}" text-anchor="middle" font-family="{SANS}" font-size="14" font-weight="900" font-style="italic" fill="{WHITE}" letter-spacing="1.8">{escape(label)}</text>
</svg>
"""
    save_svg(filename, svg)


def build_footer() -> None:
    w, h = 900, 82
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Memento Mori — Thanks for stopping by Inf-R">
  <title>Memento Mori — Thanks for stopping by Inf-R</title>
  <style>
    .glow {{ animation: fg 2.8s ease-in-out infinite; }}
    @keyframes fg {{ 0%, 100% {{ opacity: 0.55; }} 50% {{ opacity: 1.0; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="fbg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#0a1c52"/>
      <stop offset="50%" stop-color="#112c7c"/>
      <stop offset="100%" stop-color="#0a1c52"/>
    </linearGradient>
    <linearGradient id="fbar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{OCEAN_BLUE}" stop-opacity="0"/>
      <stop offset="28%" stop-color="{OCEAN_BLUE}"/>
      <stop offset="50%" stop-color="{ICE_CYAN}"/>
      <stop offset="72%" stop-color="{OCEAN_BLUE}"/>
      <stop offset="100%" stop-color="{OCEAN_BLUE}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="{w}" height="{h}" rx="6" fill="url(#fbg)" stroke="{OCEAN_BLUE}" stroke-width="1.3"/>
  <polygon points="0,0 14,0 0,24" fill="{ICE_CYAN}"/>
  <polygon points="{w},0 {w - 14},0 {w},24" fill="{ICE_CYAN}"/>
  <line x1="60" y1="22" x2="{w - 60}" y2="22" stroke="url(#fbar)" stroke-width="1.6"/>
  <g class="glow">
    <polygon points="{w / 2},14 {w / 2 + 8},22 {w / 2},30 {w / 2 - 8},22" fill="{WHITE}"/>
  </g>
  <text x="{w / 2}" y="52" text-anchor="middle" font-family="{SANS}" font-size="14" font-weight="900" font-style="italic" fill="{WHITE}" letter-spacing="3.0">MEMENTO MORI  ·  THANKS FOR STOPPING BY</text>
  <text x="{w / 2}" y="69" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="{ICE_CYAN}" letter-spacing="1.6">Inf-R  //  PERSONA 3 RELOAD EDITION</text>
</svg>
"""
    save_svg("footer.svg", svg)


def main() -> None:
    print("Building Persona 3 Reload In-Game UI & Character Assets...")

    # 3 Studio-Quality Character-Composited Screens
    build_hero_monorail()
    build_menu_dive()
    build_status_screen()

    # Clickable Persona 3 Reload LIST Navigation Menu (Roman numerals + Ice-Cyan + RANK!)
    make_p3_list_button("btn-profile.svg", "I", "Profile & Stats", "01 Engineer Stats · Codename Inf-R", "MAX", active=True, delay=0.0)
    make_p3_list_button("btn-skills.svg", "II", "Social Stats & Skills", "Go · gRPC · Kafka · Docker · K8s · TypeScript", "06", active=False, delay=0.6)
    make_p3_list_button("btn-operations.svg", "III", "Selected Operations", "AssetFlow · BlitzGate · AntriYuk · Icarus DM", "05", active=False, delay=1.2)
    make_p3_list_button("btn-telemetry.svg", "IV", "Velvet Telemetry", "GitHub Contributions · Top Languages · Streak", "04", active=False, delay=1.8)
    make_p3_list_button("btn-contact.svg", "V", "Social Link", "GitHub · Email · LinkedIn · All Repositories", "MAX", active=False, delay=2.4)

    # Section Headers
    make_section_header("h-about.svg", "I", "STATUS & PROFILE", "S.E.E.S. // MEMBER 01")
    make_section_header("h-stack.svg", "II", "SOCIAL STATS & LOADOUT", "PERSONA // SKILL CARDS")
    make_section_header("h-projects.svg", "III", "SELECTED OPERATIONS", "TARTARUS // PORTFOLIO")
    make_section_header("h-stats.svg", "IV", "VELVET TELEMETRY", "ACTIVITY // METRICS")
    make_section_header("h-contact.svg", "V", "SOCIAL LINK & DISPATCH", "COMMUNICATION // LINKS")

    # Social Stats Triangle + HP/SP Bars & Living Auto-Scan 28-Slot Skill Loadout
    build_social_stats()
    build_skill_loadout()

    # 4 Flagship Operation Cards
    make_operation_card(
        filename="card-assetflow.svg",
        op_code="OP-01",
        category="DISTRIBUTED SYSTEMS",
        title="AssetFlow",
        repo_slug="AssetFlow",
        line1="Event-driven media & document processing microservices in Go.",
        line2="Direct-to-S3 presigned URLs, gRPC contracts, and DLQ isolation.",
        highlight="gRPC · Redpanda/Kafka · OpenTelemetry · K8s HPA",
        tags=["Go", "gRPC", "Kafka", "AWS S3", "OTel", "Docker"],
        delay=0.0,
    )
    make_operation_card(
        filename="card-blitzgate.svg",
        op_code="OP-02",
        category="HIGH-CONCURRENCY",
        title="BlitzGate",
        repo_slug="BlitzGate",
        line1="Flash-sale ticketing & reliable webhook delivery engine in Go.",
        line2="Redis Lua rate limiting, HMAC anti-replay signing, and CI/CD.",
        highlight="500 VUs · 0% Overselling · 7.94ms p95 Latency",
        tags=["Go", "PostgreSQL", "Redis Lua", "Asynq", "k6"],
        delay=1.2,
    )
    make_operation_card(
        filename="card-antriyuk.svg",
        op_code="OP-03",
        category="REALTIME MOBILE",
        title="AntriYuk",
        repo_slug="AntriYuk",
        line1="Multi-role realtime digital queue platform for UMKM businesses.",
        line2="Atomic anti-duplicate RPCs, RLS security, and offline SQLite.",
        highlight="Expo Router · Strict TS · Supabase RLS · TTS & QR",
        tags=["TypeScript", "React Native", "Expo", "Supabase", "SQLite"],
        delay=2.4,
    )
    make_operation_card(
        filename="card-icarus.svg",
        op_code="OP-04",
        category="DESKTOP ENGINE",
        title="Icarus DM",
        repo_slug="Icarus_DM",
        line1="High-speed multi-connection desktop download manager for large files.",
        line2="Dynamic segment splitting, SHA-256 verification, and Chrome MV3.",
        highlight="Dynamic Segments · Real-Time Graph · SHA-256",
        tags=["Electron", "Node.js", "JavaScript", "Chrome MV3"],
        delay=3.6,
    )

    # 4 Social Link Buttons & Footer
    make_social_button("btn-github.svg", "GITHUB", delay=0.0)
    make_social_button("btn-email.svg", "EMAIL", delay=0.5)
    make_social_button("btn-linkedin.svg", "LINKEDIN", delay=1.0)
    make_social_button("btn-repos-sm.svg", "REPOSITORIES", delay=1.5)
    build_footer()

    print("All Persona 3 Reload Game UI assets built successfully!")


if __name__ == "__main__":
    main()
