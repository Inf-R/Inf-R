#!/usr/bin/env python3
"""
Persona 3 Reload (S.E.E.S. / Dark Hour) Animated SVG Asset Generator for Inf-R.

Generates GitHub-safe animated SVGs (CSS @keyframes, slanted geometric UI,
living inventory cursor, Social Stats triangle, prefers-reduced-motion):
  - Deep Midnight Navy : #050b18 / #0a1428 / #0e1d3a
  - Electric Cobalt    : #0066ff / #1a8cff
  - Luminous Cyan      : #00e5ff / #7df9ff
  - Moonlit White      : #f2f8ff / #a3bede / #617ea8
  - Dark Hour Moon     : #d4ff6b (subtle accent)

Usage:
    python scripts/generate_svgs.py
"""

from __future__ import annotations

import math
from html import escape
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets" / "p3r"

# Persona 3 Reload Palette
BG_DEEP = "#050b18"
SURFACE = "#0a1428"
SURFACE_RAISED = "#0f1f3d"
BORDER_DIM = "#1b335c"
BORDER_BLUE = "#0066ff"
COBALT = "#0066ff"
COBALT_BRIGHT = "#1a8cff"
CYAN = "#00e5ff"
CYAN_BRIGHT = "#8cf7ff"
MOON_LIME = "#d4ff6b"
TEXT_PRIMARY = "#f2f8ff"
TEXT_SECONDARY = "#a7c1e0"
TEXT_MUTED = "#6582ab"

MONO = "ui-monospace, 'SFMono-Regular', 'JetBrains Mono', 'Cascadia Code', Consolas, monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"


def save_svg(filename: str, content: str) -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    path = ASSETS_DIR / filename
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print(f"  [svg] {path.name} ({path.stat().st_size / 1024:.1f} KB)")


def p3r_corner_slashes(w: int, h: int, pad: int = 1, size: int = 10, color: str = CYAN) -> str:
    x0, y0 = pad, pad
    x1, y1 = w - pad, h - pad
    return (
        f'<path d="M{x0} {y0 + size}V{y0}H{x0 + size + 4} '
        f'M{x1 - size - 4} {y0}H{x1}V{y0 + size} '
        f'M{x0} {y1 - size}V{y1}H{x0 + size + 4} '
        f'M{x1 - size - 4} {y1}H{x1}V{y1 - size}" '
        f'fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="square"/>'
    )


# ---------------------------------------------------------------------------
# 1. Slanted S.E.E.S. Command Menu & Contact Buttons
# ---------------------------------------------------------------------------
def make_nav_button(
    filename: str,
    label: str,
    code: str = "",
    width: int = 440,
    height: int = 54,
    delay: float = 0.0,
    accent: str = CYAN,
    compact: bool = False,
) -> None:
    clip_id = f"clip-{filename.replace('.', '-')}"
    grad_id = f"grad-{filename.replace('.', '-')}"
    pad_y = 4
    pad_x = 4
    slant = 12 if compact else 16
    top_y = pad_y
    bot_y = height - pad_y
    cy = height / 2
    font_size = 13 if compact else 14
    letter_spacing = "2.2" if compact else "3.0"

    # Outer slanted parallelogram coordinates
    p1 = (pad_x + slant, top_y)
    p2 = (width - pad_x, top_y)
    p3 = (width - pad_x - slant, bot_y)
    p4 = (pad_x, bot_y)
    poly_pts = f"{p1[0]},{p1[1]} {p2[0]},{p2[1]} {p3[0]},{p3[1]} {p4[0]},{p4[1]}"

    # Left cobalt electric slash stripe inside the parallelogram
    stripe_w = 8 if compact else 11
    s_pts = (
        f"{p1[0]},{p1[1]} {p1[0] + stripe_w},{p1[1]} "
        f"{p4[0] + stripe_w},{p4[1]} {p4[0]},{p4[1]}"
    )
    # Thin luminous cyan hairline next to cobalt stripe
    s2_pts = (
        f"{p1[0] + stripe_w + 3},{p1[1]} {p1[0] + stripe_w + 6},{p1[1]} "
        f"{p4[0] + stripe_w + 6},{p4[1]} {p4[0] + stripe_w + 3},{p4[1]}"
    )

    left_caret_x = pad_x + slant + stripe_w + (10 if compact else 16)
    right_caret_x = width - pad_x - slant - (10 if compact else 16)

    code_markup = ""
    if code and not compact:
        code_markup = (
            f'<text x="{right_caret_x - 16}" y="{cy + 4}" text-anchor="end" '
            f'font-family="{MONO}" font-size="10.5" font-weight="700" fill="{TEXT_MUTED}" letter-spacing="1.2">{escape(code)}</text>'
        )
        text_x = width / 2 - 12
    else:
        text_x = width / 2 + 2

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">
  <title>{escape(label)}</title>
  <style>
    .shine {{ animation: shine 4.4s ease-in-out {delay:.2f}s infinite; }}
    @keyframes shine {{
      0%, 56% {{ transform: translateX(-110px); opacity: 0; }}
      63% {{ opacity: 0.95; }}
      89% {{ transform: translateX({width + 110}px); opacity: 0.95; }}
      100% {{ transform: translateX({width + 110}px); opacity: 0; }}
    }}
    .caret-l {{ animation: nudgeL 1.5s steps(2) infinite; }}
    .caret-r {{ animation: nudgeR 1.5s steps(2) infinite; }}
    @keyframes nudgeL {{ 50% {{ transform: translateX(4px); }} }}
    @keyframes nudgeR {{ 50% {{ transform: translateX(-4px); }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <clipPath id="{clip_id}">
      <polygon points="{poly_pts}"/>
    </clipPath>
    <linearGradient id="{grad_id}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#11264d"/>
      <stop offset="100%" stop-color="{SURFACE}"/>
    </linearGradient>
  </defs>

  <!-- Subtle offset cyan drop shadow -->
  <polygon points="{p1[0] + 3},{p1[1] + 2} {p2[0] + 3},{p2[1] + 2} {p3[0] + 3},{p3[1] + 2} {p4[0] + 3},{p4[1] + 2}" fill="{COBALT}" fill-opacity="0.28"/>

  <!-- Main slanted S.E.E.S. command panel -->
  <polygon points="{poly_pts}" fill="url(#{grad_id})" stroke="{BORDER_BLUE}" stroke-width="1.3"/>
  <polygon points="{s_pts}" fill="{COBALT}"/>
  <polygon points="{s2_pts}" fill="{accent}"/>

  <!-- Animated kinetic cyan sweep -->
  <g clip-path="url(#{clip_id})">
    <g class="shine">
      <polygon points="0,{top_y} 30,{top_y} 10,{bot_y} -20,{bot_y}" fill="{CYAN_BRIGHT}" fill-opacity="0.22"/>
      <polygon points="38,{top_y} 46,{top_y} 26,{bot_y} 18,{bot_y}" fill="{CYAN}" fill-opacity="0.16"/>
    </g>
  </g>

  <!-- Top & bottom razor cyan edge glints -->
  <line x1="{p1[0] + 22}" y1="{top_y + 1}" x2="{p2[0] - 8}" y2="{top_y + 1}" stroke="{CYAN}" stroke-opacity="0.45" stroke-width="1"/>
  <line x1="{p4[0] + 22}" y1="{bot_y - 1}" x2="{p3[0] - 8}" y2="{bot_y - 1}" stroke="{COBALT_BRIGHT}" stroke-opacity="0.55" stroke-width="1"/>

  <!-- Nudging sharp P3R cursors -->
  <g class="caret-l">
    <polygon points="{left_caret_x},{cy - 4.5} {left_caret_x + 7},{cy} {left_caret_x},{cy + 4.5}" fill="{accent}"/>
  </g>
  <g class="caret-r">
    <polygon points="{right_caret_x},{cy - 4.5} {right_caret_x - 7},{cy} {right_caret_x},{cy + 4.5}" fill="{accent}"/>
  </g>

  <text x="{text_x}" y="{cy + 4.5}" text-anchor="middle" font-family="{MONO}" font-size="{font_size}" font-weight="700" fill="{TEXT_PRIMARY}" letter-spacing="{letter_spacing}">{escape(label)}</text>
  {code_markup}
</svg>
"""
    save_svg(filename, svg)


# ---------------------------------------------------------------------------
# 2. Persona 3 Reload Section Headers
# ---------------------------------------------------------------------------
def make_section_header(filename: str, index: str, title: str, act: str) -> None:
    w, h = 900, 46
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
  <title>{escape(title)}</title>
  <style>
    .beacon {{ animation: pulse 2.4s ease-in-out infinite; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 0.48; }} 50% {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="hrule-{index}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{CYAN}" stop-opacity="0.95"/>
      <stop offset="40%" stop-color="{COBALT}" stop-opacity="0.80"/>
      <stop offset="100%" stop-color="{BORDER_DIM}" stop-opacity="0.15"/>
    </linearGradient>
  </defs>

  <!-- Slanted P3R index tag -->
  <polygon points="10,8 50,8 42,30 2,30" fill="{COBALT}"/>
  <polygon points="52,8 57,8 49,30 44,30" fill="{CYAN}"/>
  <text x="26" y="23.5" text-anchor="middle" font-family="{MONO}" font-size="12.5" font-weight="700" fill="{TEXT_PRIMARY}" letter-spacing="1.0">{escape(index)}</text>

  <!-- Pulsing cyan diamond -->
  <g class="beacon">
    <polygon points="71,19 76,14 81,19 76,24" fill="{CYAN}"/>
  </g>

  <text x="92" y="23.5" font-family="{MONO}" font-size="14.5" font-weight="700" fill="{TEXT_PRIMARY}" letter-spacing="2.6">{escape(title)}</text>
  <text x="{w - 8}" y="23" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{TEXT_MUTED}" letter-spacing="1.8">{escape(act)}</text>

  <!-- Diagonal architectural rule -->
  <line x1="2" y1="38" x2="{w - 6}" y2="38" stroke="url(#hrule-{index})" stroke-width="1.6"/>
  <polygon points="2,35 38,35 34,41 2,41" fill="{CYAN}"/>
</svg>
"""
    save_svg(filename, svg)


# ---------------------------------------------------------------------------
# 3. S.E.E.S. Tactical Status Card (Profile HUD)
# ---------------------------------------------------------------------------
def make_status_card() -> None:
    w, h = 900, 144
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="S.E.E.S. Tactical Status — Inf-R">
  <title>S.E.E.S. Tactical Status — Inf-R</title>
  <style>
    .live {{ animation: livePulse 2.1s ease-in-out infinite; }}
    @keyframes livePulse {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    .scan {{ animation: scanSweep 6.0s ease-in-out infinite; }}
    @keyframes scanSweep {{
      0%, 62% {{ transform: translateX(-120px); opacity: 0; }}
      70% {{ opacity: 0.6; }}
      94% {{ transform: translateX({w + 120}px); opacity: 0.6; }}
      100% {{ transform: translateX({w + 120}px); opacity: 0; }}
    }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <clipPath id="st-clip">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="4"/>
    </clipPath>
    <linearGradient id="st-bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0d1c38"/>
      <stop offset="100%" stop-color="{SURFACE}"/>
    </linearGradient>
    <linearGradient id="st-top" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{CYAN}"/>
      <stop offset="45%" stop-color="{COBALT}"/>
      <stop offset="100%" stop-color="{BORDER_DIM}"/>
    </linearGradient>
  </defs>

  <rect x="0" y="0" width="{w}" height="{h}" rx="4" fill="url(#st-bg)" stroke="{BORDER_DIM}" stroke-width="1.2"/>
  <rect x="1" y="1" width="{w - 2}" height="2.5" fill="url(#st-top)"/>

  <!-- Subtle diagonal P3R graphic shards & sweep -->
  <g clip-path="url(#st-clip)">
    <polygon points="730,0 845,0 795,{h} 680,{h}" fill="{COBALT}" fill-opacity="0.07"/>
    <polygon points="810,0 870,0 820,{h} 760,{h}" fill="{CYAN}" fill-opacity="0.05"/>
    <g class="scan">
      <polygon points="0,0 44,0 8,{h} -36,{h}" fill="{CYAN}" fill-opacity="0.08"/>
    </g>
  </g>

  {p3r_corner_slashes(w, h, pad=1, size=9, color=CYAN)}

  <!-- Top slanted header ribbon -->
  <polygon points="1,1 252,1 240,28 1,28" fill="{COBALT}" fill-opacity="0.88"/>
  <polygon points="252,1 259,1 247,28 240,28" fill="{CYAN}"/>
  <text x="16" y="19" font-family="{MONO}" font-size="11" font-weight="700" fill="{TEXT_PRIMARY}" letter-spacing="1.6">S.E.E.S. // MEMBER DOSSIER</text>

  <!-- Right active status indicator -->
  <circle cx="{w - 196}" cy="15" r="4" fill="{MOON_LIME}" class="live"/>
  <text x="{w - 185}" y="19" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{CYAN_BRIGHT}" letter-spacing="1.3">STATUS: ACTIVE · UTC+7</text>

  <!-- 3-Column Tactical Metadata Row -->
  <g transform="translate(22, 46)">
    <!-- Col 1: Codename & Role -->
    <text x="0" y="11" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{TEXT_MUTED}" letter-spacing="1.4">CODENAME / ROLE</text>
    <text x="0" y="31" font-family="{SANS}" font-size="14.5" font-weight="700" fill="{TEXT_PRIMARY}">Inf-R  <tspan font-family="{MONO}" font-size="11.5" font-weight="500" fill="{CYAN}">// Backend &amp; Distributed Systems</tspan></text>

    <!-- Vertical slash divider -->
    <line x1="392" y1="2" x2="384" y2="38" stroke="{BORDER_DIM}" stroke-width="1.2"/>

    <!-- Col 2: Location -->
    <text x="412" y="11" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{TEXT_MUTED}" letter-spacing="1.4">BASE LOCATION</text>
    <text x="412" y="31" font-family="{SANS}" font-size="14" font-weight="600" fill="{TEXT_PRIMARY}">Indonesia <tspan font-family="{MONO}" font-size="11" fill="{TEXT_SECONDARY}">(UTC+7)</tspan></text>

    <!-- Vertical slash divider -->
    <line x1="612" y1="2" x2="604" y2="38" stroke="{BORDER_DIM}" stroke-width="1.2"/>

    <!-- Col 3: Availability -->
    <text x="632" y="11" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{TEXT_MUTED}" letter-spacing="1.4">AVAILABILITY</text>
    <text x="632" y="31" font-family="{MONO}" font-size="12.5" font-weight="700" fill="{CYAN}">OPEN FOR OPPORTUNITIES</text>
  </g>

  <!-- Bottom Current Quest objective bar -->
  <line x1="22" y1="98" x2="{w - 22}" y2="98" stroke="{BORDER_DIM}" stroke-width="1"/>
  <polygon points="22,110 132,110 126,129 22,129" fill="{SURFACE_RAISED}" stroke="{COBALT}" stroke-width="1"/>
  <text x="74" y="123" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{CYAN}" letter-spacing="1.2">CURRENT QUEST</text>
  <text x="144" y="123.5" font-family="{SANS}" font-size="12.5" fill="{TEXT_SECONDARY}">High-concurrency <tspan fill="{TEXT_PRIMARY}" font-weight="600">Go microservices</tspan>, event-driven <tspan fill="{TEXT_PRIMARY}" font-weight="600">Kafka/gRPC pipelines</tspan> &amp; cloud-native observability.</text>
</svg>
"""
    save_svg("status.svg", svg)


# ---------------------------------------------------------------------------
# 4. P3R Social Stats Triangle (3-Axis) + Animated HP/SP Parameter Bars
# ---------------------------------------------------------------------------
def make_social_stats_and_bars() -> None:
    w, h = 900, 266

    # Left panel: Authentic Persona 3 Reload 3-Axis Luminous Social Stats Triangle
    cx, cy = 152, 148
    max_r = 76
    # Angles: Top (-90°), Bottom-Right (30°), Bottom-Left (150°)
    angles_deg = [-90, 30, 150]
    vals = [0.95, 0.86, 0.82]  # SYSTEMS, INFRA, PRODUCT

    def pt(angle_deg: float, radius: float) -> tuple[float, float]:
        rad = math.radians(angle_deg)
        return (cx + radius * math.cos(rad), cy + radius * math.sin(rad))

    def tri_points(scales: list[float]) -> str:
        coords = [pt(a, max_r * s) for a, s in zip(angles_deg, scales)]
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in coords)

    ring_100 = tri_points([1.0, 1.0, 1.0])
    ring_66 = tri_points([0.66, 0.66, 0.66])
    ring_33 = tri_points([0.33, 0.33, 0.33])
    stat_poly = tri_points(vals)
    stat_nodes = [pt(a, max_r * v) for a, v in zip(angles_deg, vals)]
    outer_nodes = [pt(a, max_r) for a in angles_deg]

    # Right panel: 4 P3R Slanted HP/SP Parameter Bars with .grow & .glint
    pillars = [
        ("Backend & Distributed Systems", "Go · Gin · gRPC · Redpanda · Redis Lua · Postgres", 95, "LV.MAX", 0.0),
        ("Cloud, DevOps & Observability", "Distroless Docker · K8s HPA · AWS · OTel · CI/CD", 86, "LV.06", 0.25),
        ("Realtime Mobile Engineering", "React Native Expo · Strict TS · Supabase · SQLite", 82, "LV.05", 0.50),
        ("Desktop & Browser Tooling", "Electron · Node.js · Chrome MV3 · Multi-Segment", 78, "LV.05", 0.75),
    ]

    bar_x = 338
    bar_w = 468
    bars_svg = []
    for i, (name, sub, pct, lv, delay) in enumerate(pillars):
        y = 32 + i * 56
        fill_w = int(bar_w * (pct / 100.0))
        clip_id = f"bclip-{i}"
        bars_svg.append(
            f"""
  <g transform="translate(0, {y})">
    <text x="{bar_x}" y="12" font-family="{SANS}" font-size="13.5" font-weight="700" fill="{TEXT_PRIMARY}">{escape(name)}</text>
    <text x="{bar_x + bar_w + 68}" y="12" text-anchor="end" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{CYAN}">{lv}</text>
    <text x="{bar_x}" y="27" font-family="{MONO}" font-size="9.8" fill="{TEXT_MUTED}">{escape(sub)}</text>

    <!-- Slanted P3R track -->
    <polygon points="{bar_x + 6},34 {bar_x + bar_w + 6},34 {bar_x + bar_w},46 {bar_x},46" fill="{BG_DEEP}" stroke="{BORDER_DIM}" stroke-width="1"/>

    <!-- Animated fill bar (.grow) + kinetic cyan glint (.glint) -->
    <clipPath id="{clip_id}">
      <polygon points="{bar_x + 7},35 {bar_x + fill_w + 5},35 {bar_x + fill_w - 1},45 {bar_x + 1},45"/>
    </clipPath>
    <g clip-path="url(#{clip_id})">
      <rect x="{bar_x}" y="34" width="{fill_w + 8}" height="12" fill="url(#p3BarGrad)" class="grow" style="animation-delay:{delay:.2f}s"/>
      <g class="glint" style="animation-delay:{delay + 0.6:.2f}s">
        <polygon points="{bar_x - 36},34 {bar_x - 14},34 {bar_x - 22},46 {bar_x - 44},46" fill="#ffffff" fill-opacity="0.42"/>
      </g>
    </g>

    <!-- Percentage readout -->
    <text x="{bar_x + bar_w + 68}" y="44" text-anchor="end" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{TEXT_SECONDARY}">{pct}%</text>
  </g>"""
        )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Persona 3 Reload Social Stats and Engineering Parameters">
  <title>Persona 3 Reload Social Stats &amp; Engineering Parameters</title>
  <style>
    .grow {{ transform-box: fill-box; transform-origin: 0 50%; animation: grow 1.2s ease-out backwards; }}
    @keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
    .glint {{ animation: glint 3.8s ease-in-out infinite; }}
    @keyframes glint {{
      0%, 45% {{ transform: translateX(0); opacity: 0; }}
      55% {{ opacity: 1; }}
      90% {{ transform: translateX({bar_w + 60}px); opacity: 1; }}
      100% {{ transform: translateX({bar_w + 60}px); opacity: 0; }}
    }}
    .radar-pulse {{ animation: rpulse 3.0s ease-in-out infinite; }}
    @keyframes rpulse {{ 0%, 100% {{ fill-opacity: 0.28; }} 50% {{ fill-opacity: 0.44; }} }}
    .node-pulse {{ animation: npulse 2.2s ease-in-out infinite; }}
    @keyframes npulse {{ 0%, 100% {{ opacity: 0.65; }} 50% {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="p3BarGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#0044cc"/>
      <stop offset="58%" stop-color="{COBALT_BRIGHT}"/>
      <stop offset="100%" stop-color="{CYAN}"/>
    </linearGradient>
    <linearGradient id="triFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{CYAN}"/>
      <stop offset="100%" stop-color="{COBALT}"/>
    </linearGradient>
  </defs>

  <rect x="0" y="0" width="{w}" height="{h}" rx="4" fill="{SURFACE}" stroke="{BORDER_DIM}" stroke-width="1.2"/>
  <rect x="1" y="1" width="{w - 2}" height="2" fill="url(#p3BarGrad)"/>
  {p3r_corner_slashes(w, h, pad=1, size=9, color=CYAN)}

  <!-- Left Panel Title: P3R Social Stats Triangle -->
  <polygon points="1,1 180,1 168,26 1,26" fill="{COBALT}" fill-opacity="0.85"/>
  <polygon points="180,1 186,1 174,26 168,26" fill="{CYAN}"/>
  <text x="14" y="17.5" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{TEXT_PRIMARY}" letter-spacing="1.5">SOCIAL STATS // P3R</text>

  <!-- Concentric 3-Axis Radar Web -->
  <polygon points="{ring_100}" fill="{BG_DEEP}" fill-opacity="0.6" stroke="{BORDER_DIM}" stroke-width="1.2"/>
  <polygon points="{ring_66}" fill="none" stroke="{BORDER_DIM}" stroke-width="0.9" stroke-dasharray="3,3"/>
  <polygon points="{ring_33}" fill="none" stroke="{BORDER_DIM}" stroke-width="0.8" stroke-dasharray="2,3"/>
  <!-- Axis spokes -->
  <line x1="{cx}" y1="{cy}" x2="{outer_nodes[0][0]:.1f}" y2="{outer_nodes[0][1]:.1f}" stroke="{BORDER_DIM}" stroke-width="1"/>
  <line x1="{cx}" y1="{cy}" x2="{outer_nodes[1][0]:.1f}" y2="{outer_nodes[1][1]:.1f}" stroke="{BORDER_DIM}" stroke-width="1"/>
  <line x1="{cx}" y1="{cy}" x2="{outer_nodes[2][0]:.1f}" y2="{outer_nodes[2][1]:.1f}" stroke="{BORDER_DIM}" stroke-width="1"/>

  <!-- Luminous Cyan Filled Stat Polygon -->
  <polygon points="{stat_poly}" fill="url(#triFill)" stroke="{CYAN}" stroke-width="2" class="radar-pulse"/>
  <!-- Glowing Vertex Nodes -->
  <circle cx="{stat_nodes[0][0]:.1f}" cy="{stat_nodes[0][1]:.1f}" r="4" fill="{CYAN_BRIGHT}" class="node-pulse"/>
  <circle cx="{stat_nodes[1][0]:.1f}" cy="{stat_nodes[1][1]:.1f}" r="3.6" fill="{CYAN}" class="node-pulse"/>
  <circle cx="{stat_nodes[2][0]:.1f}" cy="{stat_nodes[2][1]:.1f}" r="3.6" fill="{CYAN}" class="node-pulse"/>

  <!-- Triangle Axis Labels -->
  <text x="{cx}" y="{cy - max_r - 20}" text-anchor="middle" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{CYAN}" letter-spacing="1.4">SYSTEMS</text>
  <text x="{cx}" y="{cy - max_r - 7}" text-anchor="middle" font-family="{MONO}" font-size="9.5" fill="{TEXT_PRIMARY}">RANK MAX · 95</text>

  <text x="{outer_nodes[1][0] + 10:.1f}" y="{outer_nodes[1][1] + 18:.1f}" text-anchor="middle" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{CYAN}" letter-spacing="1.2">INFRA</text>
  <text x="{outer_nodes[1][0] + 10:.1f}" y="{outer_nodes[1][1] + 31:.1f}" text-anchor="middle" font-family="{MONO}" font-size="9.5" fill="{TEXT_SECONDARY}">LV.6 · 86</text>

  <text x="{outer_nodes[2][0] - 8:.1f}" y="{outer_nodes[2][1] + 18:.1f}" text-anchor="middle" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{CYAN}" letter-spacing="1.2">PRODUCT</text>
  <text x="{outer_nodes[2][0] - 8:.1f}" y="{outer_nodes[2][1] + 31:.1f}" text-anchor="middle" font-family="{MONO}" font-size="9.5" fill="{TEXT_SECONDARY}">LV.5 · 82</text>

  <!-- Vertical diagonal divider separating Radar & Parameter Bars -->
  <line x1="314" y1="22" x2="300" y2="{h - 22}" stroke="{BORDER_BLUE}" stroke-opacity="0.45" stroke-width="1.2"/>

  <!-- Right Panel: 4 P3R Parameter Bars -->
  {''.join(bars_svg)}
</svg>
"""
    save_svg("levels.svg", svg)


# ---------------------------------------------------------------------------
# 5. Persona Skill Loadout Grid (Living Auto-Scanning .sel Cursor like NezzyGremory!)
# ---------------------------------------------------------------------------
def make_inventory_loadout() -> None:
    w = 900
    cols = 7
    rows = 4
    cell_w = 114
    cell_h = 52
    gap_x = 8
    gap_y = 10
    start_x = 27
    start_y = 58
    h = start_y + rows * cell_h + (rows - 1) * gap_y + 24  # 318 px

    # 28 curated professional technologies in 4 categories (7 per row)
    grid_items = [
        # Row 0: CORE & LANGUAGES
        ("CORE", "Go"),
        ("CORE", "TypeScript"),
        ("CORE", "JavaScript"),
        ("CORE", "Python"),
        ("CORE", "SQL"),
        ("CORE", "Bash"),
        ("CORE", "Linux"),
        # Row 1: BACKEND & DATA MESH
        ("MESH", "Gin"),
        ("MESH", "gRPC"),
        ("MESH", "Protobuf"),
        ("MESH", "PostgreSQL"),
        ("MESH", "Redis Lua"),
        ("MESH", "Redpanda"),
        ("MESH", "Asynq"),
        # Row 2: CLOUD & OBSERVABILITY
        ("CLOUD", "Docker"),
        ("CLOUD", "K8s HPA"),
        ("CLOUD", "AWS EC2"),
        ("CLOUD", "AWS VPC"),
        ("CLOUD", "AWS S3"),
        ("CLOUD", "OpenTel"),
        ("CLOUD", "Prometheus"),
        # Row 3: APPS & DELIVERY
        ("APPS", "React Native"),
        ("APPS", "Expo"),
        ("APPS", "Supabase"),
        ("APPS", "SQLite"),
        ("APPS", "Electron"),
        ("APPS", "Chrome MV3"),
        ("APPS", "CI / CD"),
    ]

    cat_colors = {
        "CORE": CYAN,
        "MESH": COBALT_BRIGHT,
        "CLOUD": MOON_LIME,
        "APPS": "#70b5ff",
    }

    slots_svg = []
    kf_entries = []
    total = len(grid_items)
    for idx, (cat, name) in enumerate(grid_items):
        r = idx // cols
        c = idx % cols
        dx = c * (cell_w + gap_x)
        dy = r * (cell_h + gap_y)
        x = start_x + dx
        y = start_y + dy
        pct = (idx / total) * 100.0
        kf_entries.append(f"{pct:.3f}%{{transform:translate({dx}px,{dy}px)}}")

        dot_col = cat_colors[cat]
        # Chamfered P3R skill card slot
        slots_svg.append(
            f"""  <g transform="translate({x}, {y})">
    <polygon points="8,0 {cell_w},0 {cell_w},{cell_h - 8} {cell_w - 8},{cell_h} 0,{cell_h} 0,8" fill="{SURFACE_RAISED}" stroke="{BORDER_DIM}" stroke-width="1"/>
    <circle cx="13" cy="13" r="2.5" fill="{dot_col}"/>
    <text x="22" y="16" font-family="{MONO}" font-size="8.5" font-weight="700" fill="{TEXT_MUTED}" letter-spacing="1.0">{escape(cat)}</text>
    <text x="{cell_w / 2}" y="37" text-anchor="middle" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{TEXT_PRIMARY}">{escape(name)}</text>
  </g>"""
        )

    keyframes_sel = "".join(kf_entries) + "100%{transform:translate(0px,0px)}"

    # Living cyan reticle shape positioned at (start_x, start_y) and animated via translate(dx, dy)
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Persona Skill Loadout — 28 Technologies">
  <title>Persona Skill Loadout — 28 Technologies</title>
  <style>
    .sel {{ animation: sel 28s steps(1) infinite; }}
    @keyframes sel {{{keyframes_sel}}}
    .reticle-glow {{ animation: rglow 1.0s ease-in-out infinite; }}
    @keyframes rglow {{ 0%, 100% {{ stroke-opacity: 0.75; }} 50% {{ stroke-opacity: 1; }} }}
    .scan-dot {{ animation: spulse 1.6s ease-in-out infinite; }}
    @keyframes spulse {{ 0%, 100% {{ opacity: 0.4; }} 50% {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="invTop" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{CYAN}"/>
      <stop offset="50%" stop-color="{COBALT}"/>
      <stop offset="100%" stop-color="{BORDER_DIM}"/>
    </linearGradient>
  </defs>

  <rect x="0" y="0" width="{w}" height="{h}" rx="4" fill="{SURFACE}" stroke="{BORDER_DIM}" stroke-width="1.2"/>
  <rect x="1" y="1" width="{w - 2}" height="2" fill="url(#invTop)"/>
  {p3r_corner_slashes(w, h, pad=1, size=9, color=CYAN)}

  <!-- Top slanted HUD bar -->
  <polygon points="1,1 248,1 236,30 1,30" fill="{COBALT}" fill-opacity="0.88"/>
  <polygon points="248,1 255,1 243,30 236,30" fill="{CYAN}"/>
  <text x="16" y="19.5" font-family="{MONO}" font-size="11" font-weight="700" fill="{TEXT_PRIMARY}" letter-spacing="1.6">PERSONA // SKILL LOADOUT</text>

  <!-- Right live scanner status -->
  <circle cx="{w - 196}" cy="16" r="3.5" fill="{CYAN}" class="scan-dot"/>
  <text x="{w - 185}" y="19.5" font-family="{MONO}" font-size="10.5" fill="{TEXT_SECONDARY}" letter-spacing="1.2">28 EQUIPPED · AUTO-SCAN</text>

  <!-- 28 Uniform Skill Card Slots -->
  {''.join(slots_svg)}

  <!-- Living Auto-Scanning Cyan Reticle (.sel) -->
  <g transform="translate({start_x}, {start_y})">
    <g class="sel">
      <polygon points="8,0 {cell_w},0 {cell_w},{cell_h - 8} {cell_w - 8},{cell_h} 0,{cell_h} 0,8" fill="{CYAN}" fill-opacity="0.14" stroke="{CYAN}" stroke-width="2" class="reticle-glow"/>
      <!-- Sharp corner lock-on ticks -->
      <path d="M-2 10V-2H12 M{cell_w - 10} -2H{cell_w + 2}V10 M-2 {cell_h - 10}V{cell_h + 2}H10 M{cell_w - 12} {cell_h + 2}H{cell_w + 2}V{cell_h - 10}" fill="none" stroke="{CYAN_BRIGHT}" stroke-width="2"/>
    </g>
  </g>
</svg>
"""
    save_svg("inventory.svg", svg)


# ---------------------------------------------------------------------------
# 6. Clickable S.E.E.S. Operation Dossier Cards (2x2 Flagship Projects)
# ---------------------------------------------------------------------------
def make_project_card(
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
    w, h = 450, 222
    pad = 4
    cw, ch = w - pad * 2, h - pad * 2
    clip_id = f"pclip-{filename.replace('.', '-')}"

    pills = []
    px = pad + 20
    py = pad + 142
    for tag in tags:
        pw = int(len(tag) * 6.4 + 18)
        pills.append(
            f'<rect x="{px}" y="{py}" width="{pw}" height="22" rx="2" fill="{SURFACE_RAISED}" stroke="{BORDER_DIM}" stroke-width="1"/>'
            f'<text x="{px + pw / 2}" y="{py + 14.5}" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{TEXT_SECONDARY}">{escape(tag)}</text>'
        )
        px += pw + 7

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
  <title>{escape(op_code)} — {escape(title)}</title>
  <style>
    .card-shine {{ animation: cshine 6.2s ease-in-out {delay:.2f}s infinite; }}
    @keyframes cshine {{
      0%, 66% {{ transform: translateX(-95px); opacity: 0; }}
      74% {{ opacity: 0.85; }}
      95% {{ transform: translateX({w + 95}px); opacity: 0.85; }}
      100% {{ transform: translateX({w + 95}px); opacity: 0; }}
    }}
    .live-dot {{ animation: lpulse 2.2s ease-in-out {delay:.2f}s infinite; }}
    @keyframes lpulse {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <clipPath id="{clip_id}">
      <rect x="{pad + 1}" y="{pad + 1}" width="{cw - 2}" height="{ch - 2}" rx="4"/>
    </clipPath>
    <linearGradient id="top-{clip_id}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{CYAN}"/>
      <stop offset="55%" stop-color="{COBALT}"/>
      <stop offset="100%" stop-color="{BORDER_DIM}"/>
    </linearGradient>
    <linearGradient id="bg-{clip_id}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0d1b36"/>
      <stop offset="100%" stop-color="{SURFACE}"/>
    </linearGradient>
  </defs>

  <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" rx="4" fill="url(#bg-{clip_id})" stroke="{BORDER_BLUE}" stroke-opacity="0.72" stroke-width="1.1"/>
  <rect x="{pad + 1}" y="{pad + 1}" width="{cw - 2}" height="3" fill="url(#top-{clip_id})"/>

  <!-- Subtle P3R diagonal geometry + animated cyan sweep -->
  <g clip-path="url(#{clip_id})">
    <polygon points="{w - 92},{pad} {w - 28},{pad} {w - 78},{h - pad} {w - 142},{h - pad}" fill="{COBALT}" fill-opacity="0.09"/>
    <g class="card-shine">
      <polygon points="0,{pad} 34,{pad} -16,{h - pad} -50,{h - pad}" fill="{CYAN_BRIGHT}" fill-opacity="0.14"/>
    </g>
  </g>

  {p3r_corner_slashes(w, h, pad=pad + 1, size=8, color=CYAN)}

  <!-- Top-left slanted Operation Code badge -->
  <polygon points="{pad + 1},{pad + 4} {pad + 78},{pad + 4} {pad + 68},{pad + 27} {pad + 1},{pad + 27}" fill="{COBALT}"/>
  <polygon points="{pad + 78},{pad + 4} {pad + 84},{pad + 4} {pad + 74},{pad + 27} {pad + 68},{pad + 27}" fill="{CYAN}"/>
  <text x="{pad + 36}" y="{pad + 19.5}" text-anchor="middle" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{TEXT_PRIMARY}" letter-spacing="1.2">{escape(op_code)}</text>

  <!-- Category tag + live dot -->
  <circle cx="{pad + 98}" cy="{pad + 16}" r="3" fill="{CYAN}" class="live-dot"/>
  <text x="{pad + 108}" y="{pad + 19.5}" font-family="{MONO}" font-size="10" font-weight="700" fill="{CYAN}" letter-spacing="1.4">{escape(category)}</text>

  <!-- Project Title -->
  <text x="{pad + 20}" y="{pad + 62}" font-family="{SANS}" font-size="20" font-weight="700" fill="{TEXT_PRIMARY}">{escape(title)}</text>

  <!-- Concise architectural summary -->
  <text x="{pad + 20}" y="{pad + 86}" font-family="{SANS}" font-size="12" fill="{TEXT_SECONDARY}">{escape(line1)}</text>
  <text x="{pad + 20}" y="{pad + 103}" font-family="{SANS}" font-size="12" fill="{TEXT_SECONDARY}">{escape(line2)}</text>

  <!-- Engineering proof highlight -->
  <text x="{pad + 20}" y="{pad + 127}" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{CYAN_BRIGHT}">&#x25C6; {escape(highlight)}</text>

  <!-- Tech pills -->
  {''.join(pills)}

  <!-- Footer bar -->
  <line x1="{pad + 20}" y1="{pad + 178}" x2="{w - pad - 20}" y2="{pad + 178}" stroke="{BORDER_DIM}" stroke-width="1"/>
  <text x="{pad + 20}" y="{pad + 198}" font-family="{MONO}" font-size="10" fill="{TEXT_MUTED}">github.com/Inf-R/{escape(repo_slug)}</text>
  <text x="{w - pad - 20}" y="{pad + 198}" text-anchor="end" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{CYAN}">ACCESS FILE &#x2197;</text>
</svg>
"""
    save_svg(filename, svg)


# ---------------------------------------------------------------------------
# 7. Persona 3 Reload S.E.E.S. Footer
# ---------------------------------------------------------------------------
def make_footer() -> None:
    w, h = 900, 78
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="End of Dark Hour — Inf-R">
  <title>End of Dark Hour — Inf-R</title>
  <style>
    .glow {{ animation: fglow 3.0s ease-in-out infinite; }}
    @keyframes fglow {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="fline" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{COBALT}" stop-opacity="0"/>
      <stop offset="25%" stop-color="{COBALT}" stop-opacity="0.85"/>
      <stop offset="50%" stop-color="{CYAN}" stop-opacity="1"/>
      <stop offset="75%" stop-color="{COBALT}" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="{COBALT}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect x="0" y="0" width="{w}" height="{h}" rx="4" fill="{SURFACE}" stroke="{BORDER_DIM}" stroke-width="1.2"/>
  {p3r_corner_slashes(w, h, pad=1, size=9, color=CYAN)}

  <line x1="60" y1="22" x2="{w - 60}" y2="22" stroke="url(#fline)" stroke-width="1.4"/>
  <g class="glow">
    <polygon points="{w / 2},15 {w / 2 + 7},22 {w / 2},29 {w / 2 - 7},22" fill="{CYAN}"/>
  </g>

  <text x="{w / 2}" y="49" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="700" fill="{TEXT_PRIMARY}" letter-spacing="2.8">MEMENTO MORI  ·  THANKS FOR STOPPING BY</text>
  <text x="{w / 2}" y="65" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{TEXT_MUTED}" letter-spacing="1.4">Inf-R  //  S.E.E.S. DARK HOUR EDITION  ·  BUILT WITH PYTHON &amp; SVG</text>
</svg>
"""
    save_svg("footer.svg", svg)


def main() -> None:
    print("Generating Persona 3 Reload (S.E.E.S.) animated SVG assets...")

    # S.E.E.S. Command Navigation Menu (no Connect Four!)
    make_nav_button("btn-stack.svg", "SKILL & PARAMETERS", "02", width=440, delay=0.0)
    make_nav_button("btn-projects.svg", "SELECTED OPERATIONS", "03", width=440, delay=0.55)
    make_nav_button("btn-stats.svg", "VELVET TELEMETRY", "04", width=440, delay=1.10)
    make_nav_button("btn-repos.svg", "ALL REPOS", width=218, height=50, delay=1.65, compact=True)
    make_nav_button("btn-contact.svg", "SOCIAL LINK", width=218, height=50, delay=2.05, compact=True)

    # Section Headers (01..05)
    make_section_header("h-about.svg", "01", "PROFILE", "S.E.E.S. // PROLOGUE")
    make_section_header("h-stack.svg", "02", "PARAMETERS & LOADOUT", "PERSONA // SKILL SET")
    make_section_header("h-projects.svg", "03", "SELECTED OPERATIONS", "TARTARUS // PORTFOLIO")
    make_section_header("h-stats.svg", "04", "TELEMETRY & ACTIVITY", "VELVET // METRICS")
    make_section_header("h-contact.svg", "05", "SOCIAL LINK & DISPATCH", "S.E.E.S. // CONTACT")

    # Tactical Status, Social Stats Triangle + HP/SP Bars, and Living Auto-Scan Loadout
    make_status_card()
    make_social_stats_and_bars()
    make_inventory_loadout()

    # 4 Flagship Professional S.E.E.S. Operation Cards
    make_project_card(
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
    make_project_card(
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
    make_project_card(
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
    make_project_card(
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

    # 4 Symmetrical Contact Buttons
    make_nav_button("btn-github.svg", "GITHUB", width=210, height=50, delay=0.0, compact=True)
    make_nav_button("btn-email.svg", "EMAIL", width=210, height=50, delay=0.5, compact=True)
    make_nav_button("btn-linkedin.svg", "LINKEDIN", width=210, height=50, delay=1.0, compact=True)
    make_nav_button("btn-repos-sm.svg", "REPOSITORIES", width=210, height=50, delay=1.5, compact=True)

    # Footer
    make_footer()
    print("All Persona 3 Reload SVG assets generated successfully!")


if __name__ == "__main__":
    main()
