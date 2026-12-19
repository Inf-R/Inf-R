#!/usr/bin/env python3
"""
Warm Noir / Theatrical Animated SVG Asset Generator for Inf-R GitHub Profile README.

Generates cohesive, GitHub-safe animated SVGs (CSS @keyframes, crisp typography,
prefers-reduced-motion support) matching the Warm Noir palette:
  - Obsidian surfaces : #0c0a0b / #141112 / #1b1618
  - Spotlight gold    : #f0c068 / #ffebb8 / #a68042
  - Velvet crimson    : #9e2a2b / #d4444a / #5a1a1d
  - Warm ivory text   : #f2ece1 / #b8ada2 / #7d726a

Usage:
    python scripts/generate_svgs.py
"""

from __future__ import annotations

from html import escape
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"

# Color palette
BG_DEEP = "#0c0a0b"
SURFACE = "#141112"
SURFACE_RAISED = "#1b1618"
BORDER_DIM = "#2b2224"
BORDER_CRIMSON = "#631d21"
CRIMSON = "#a62b31"
CRIMSON_BRIGHT = "#d4454c"
GOLD = "#f0c068"
GOLD_BRIGHT = "#ffebb8"
GOLD_DIM = "#9c783c"
TEXT_PRIMARY = "#f2ece1"
TEXT_SECONDARY = "#b8ada2"
TEXT_MUTED = "#80756d"

MONO = "ui-monospace, 'SFMono-Regular', 'JetBrains Mono', 'Cascadia Code', Consolas, monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"


def save_svg(filename: str, content: str) -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    path = ASSETS_DIR / filename
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print(f"  [svg] {path.name} ({path.stat().st_size / 1024:.1f} KB)")


def corner_brackets(w: int, h: int, size: int = 8, color: str = GOLD, inset: int = 1) -> str:
    x0, y0 = inset, inset
    x1, y1 = w - inset, h - inset
    return (
        f'<path d="M{x0} {y0 + size}V{y0}H{x0 + size} '
        f'M{x1 - size} {y0}H{x1}V{y0 + size} '
        f'M{x0} {y1 - size}V{y1}H{x0 + size} '
        f'M{x1 - size} {y1}H{x1}V{y1 - size}" '
        f'fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="square"/>'
    )


# ---------------------------------------------------------------------------
# 1. Animated Navigation & Contact Buttons
# ---------------------------------------------------------------------------
def make_nav_button(
    filename: str,
    label: str,
    sublabel: str = "",
    width: int = 440,
    height: int = 54,
    delay: float = 0.0,
    accent: str = GOLD,
    compact: bool = False,
) -> None:
    clip_id = f"clip-{filename.replace('.', '-')}"
    grad_id = f"grad-{filename.replace('.', '-')}"
    pad_y = 3
    pad_x = 3
    bw = width - pad_x * 2
    bh = height - pad_y * 2
    cy = height / 2
    font_size = 13 if compact else 14
    letter_spacing = "2.2" if compact else "3.0"
    esc_label = escape(label)
    esc_sub = escape(sublabel)

    # Side carets that nudge subtly (inspired by AHTURRR, elevated to Warm Noir)
    caret_y = cy + 0.5
    left_x = pad_x + (17 if compact else 23)
    right_x = width - pad_x - (17 if compact else 23)

    sub_markup = ""
    if sublabel and not compact:
        sub_markup = (
            f'<text x="{width - pad_x - 42}" y="{cy + 4}" text-anchor="end" '
            f'font-family="{MONO}" font-size="10" fill="{TEXT_MUTED}" letter-spacing="1.2">{esc_sub}</text>'
        )
        text_x = width / 2 - 20
    else:
        text_x = width / 2

    x0, y0 = pad_x + 1, pad_y + 1
    x1, y1 = width - pad_x - 1, height - pad_y - 1
    sz = 7
    brackets = (
        f'<path d="M{x0} {y0 + sz}V{y0}H{x0 + sz} '
        f'M{x1 - sz} {y0}H{x1}V{y0 + sz} '
        f'M{x0} {y1 - sz}V{y1}H{x0 + sz} '
        f'M{x1 - sz} {y1}H{x1}V{y1 - sz}" '
        f'fill="none" stroke="{accent}" stroke-width="1.5" stroke-linecap="square"/>'
    )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{esc_label}">
  <title>{esc_label}</title>
  <style>
    .shine {{ animation: shine 4.6s ease-in-out {delay:.2f}s infinite; }}
    @keyframes shine {{
      0%, 55% {{ transform: translateX(-110px); opacity: 0; }}
      62% {{ opacity: 0.9; }}
      88% {{ transform: translateX({width + 110}px); opacity: 0.9; }}
      100% {{ transform: translateX({width + 110}px); opacity: 0; }}
    }}
    .caret-l {{ animation: nudgeL 1.6s steps(2) infinite; }}
    .caret-r {{ animation: nudgeR 1.6s steps(2) infinite; }}
    @keyframes nudgeL {{ 50% {{ transform: translateX(4px); }} }}
    @keyframes nudgeR {{ 50% {{ transform: translateX(-4px); }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <clipPath id="{clip_id}">
      <rect x="{pad_x + 2}" y="{pad_y + 2}" width="{bw - 4}" height="{bh - 4}" rx="3"/>
    </clipPath>
    <linearGradient id="{grad_id}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#221b1d"/>
      <stop offset="100%" stop-color="{SURFACE}"/>
    </linearGradient>
  </defs>

  <rect x="{pad_x}" y="{pad_y}" width="{bw}" height="{bh}" rx="4" fill="{BG_DEEP}"/>
  <rect x="{pad_x + 1}" y="{pad_y + 1}" width="{bw - 2}" height="{bh - 2}" rx="3" fill="url(#{grad_id})" stroke="{BORDER_CRIMSON}" stroke-width="1"/>
  <!-- Top warm hairline + bottom crimson shadow bar -->
  <line x1="{pad_x + 12}" y1="{pad_y + 2}" x2="{width - pad_x - 12}" y2="{pad_y + 2}" stroke="{GOLD_DIM}" stroke-opacity="0.45" stroke-width="1"/>
  <rect x="{pad_x + 2}" y="{height - pad_y - 5}" width="{bw - 4}" height="3" fill="{CRIMSON}" fill-opacity="0.45"/>

  <!-- Animated golden sweep -->
  <g clip-path="url(#{clip_id})">
    <g class="shine">
      <polygon points="0,{pad_y} 26,{pad_y} 8,{height - pad_y} -18,{height - pad_y}" fill="{GOLD_BRIGHT}" fill-opacity="0.16"/>
      <polygon points="34,{pad_y} 42,{pad_y} 24,{height - pad_y} 16,{height - pad_y}" fill="{GOLD}" fill-opacity="0.11"/>
    </g>
  </g>

  {brackets}

  <!-- Animated side indicators -->
  <g class="caret-l">
    <polygon points="{left_x},{caret_y - 4.5} {left_x + 6},{caret_y} {left_x},{caret_y + 4.5}" fill="{accent}"/>
  </g>
  <g class="caret-r">
    <polygon points="{right_x},{caret_y - 4.5} {right_x - 6},{caret_y} {right_x},{caret_y + 4.5}" fill="{accent}"/>
  </g>

  <text x="{text_x}" y="{cy + 4.5}" text-anchor="middle" font-family="{MONO}" font-size="{font_size}" font-weight="700" fill="{TEXT_PRIMARY}" letter-spacing="{letter_spacing}">{esc_label}</text>
  {sub_markup}
</svg>
"""
    save_svg(filename, svg)


# ---------------------------------------------------------------------------
# 2. Animated Section Headers
# ---------------------------------------------------------------------------
def make_section_header(filename: str, index: str, title: str, act: str) -> None:
    w, h = 900, 44
    esc_title = escape(title)
    esc_act = escape(act)
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc_title}">
  <title>{esc_title}</title>
  <style>
    .beacon {{ animation: pulse 2.6s ease-in-out infinite; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="rule-{index}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{GOLD}" stop-opacity="0.85"/>
      <stop offset="35%" stop-color="{CRIMSON}" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{BORDER_DIM}" stop-opacity="0.15"/>
    </linearGradient>
  </defs>

  <rect width="{w}" height="{h}" fill="{BG_DEEP}" fill-opacity="0"/>
  <!-- Left theatrical diamond beacon -->
  <g class="beacon">
    <polygon points="10,20 16,14 22,20 16,26" fill="{GOLD}"/>
  </g>
  <text x="32" y="24" font-family="{MONO}" font-size="13" font-weight="700" fill="{GOLD}" letter-spacing="1.5">{index}</text>
  <text x="58" y="24" font-family="{MONO}" font-size="13" fill="{CRIMSON_BRIGHT}">//</text>
  <text x="82" y="24" font-family="{MONO}" font-size="14" font-weight="700" fill="{TEXT_PRIMARY}" letter-spacing="2.4">{esc_title}</text>
  <text x="{w - 8}" y="23" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{TEXT_MUTED}" letter-spacing="1.8">{esc_act}</text>

  <!-- Crisp architectural underline -->
  <line x1="8" y1="36" x2="{w - 8}" y2="36" stroke="url(#rule-{index})" stroke-width="1.5"/>
  <rect x="8" y="34" width="24" height="4" fill="{GOLD}"/>
</svg>
"""
    save_svg(filename, svg)


# ---------------------------------------------------------------------------
# 3. Core Engineering Focus Meter (Animated Progress Bars)
# ---------------------------------------------------------------------------
def make_focus_bars() -> None:
    w, h = 900, 232
    pillars = [
        ("Backend & Distributed Systems", "Go · Gin · gRPC · Redpanda · Redis Lua · Postgres", 95, 0.0),
        ("Cloud, DevOps & Observability", "Distroless Docker · K8s HPA · AWS · OTel · CI/CD", 86, 0.15),
        ("Realtime Mobile Engineering", "React Native Expo · Strict TS · Supabase · SQLite", 82, 0.30),
        ("Desktop & Browser Tooling", "Electron · Node.js · Chrome MV3 · Multi-Segment I/O", 78, 0.45),
    ]

    bar_x = 378
    bar_w = 446
    rows_svg = []
    for i, (name, sub, pct, delay) in enumerate(pillars):
        y = 32 + i * 48
        fill_w = int(bar_w * (pct / 100.0))
        rows_svg.append(
            f"""
  <g transform="translate(0, {y})">
    <text x="24" y="13" font-family="{SANS}" font-size="13.5" font-weight="600" fill="{TEXT_PRIMARY}">{escape(name)}</text>
    <text x="24" y="30" font-family="{MONO}" font-size="10" fill="{TEXT_MUTED}">{escape(sub)}</text>

    <!-- Track -->
    <rect x="{bar_x}" y="9" width="{bar_w}" height="12" rx="2" fill="{BG_DEEP}" stroke="{BORDER_DIM}" stroke-width="1"/>
    <!-- Subtle tick divisions -->
    <line x1="{bar_x + bar_w * 0.25:.0f}" y1="9" x2="{bar_x + bar_w * 0.25:.0f}" y2="21" stroke="{BORDER_DIM}" stroke-width="1"/>
    <line x1="{bar_x + bar_w * 0.50:.0f}" y1="9" x2="{bar_x + bar_w * 0.50:.0f}" y2="21" stroke="{BORDER_DIM}" stroke-width="1"/>
    <line x1="{bar_x + bar_w * 0.75:.0f}" y1="9" x2="{bar_x + bar_w * 0.75:.0f}" y2="21" stroke="{BORDER_DIM}" stroke-width="1"/>

    <!-- Filled bar -->
    <rect x="{bar_x + 1}" y="10" width="{fill_w - 2}" height="10" rx="1.5" fill="url(#barGrad)" class="bar-glow" style="animation-delay:{delay:.2f}s"/>
    <!-- Hot gold tip -->
    <rect x="{bar_x + fill_w - 4}" y="10" width="3" height="10" rx="1" fill="{GOLD_BRIGHT}"/>

    <!-- Metric label -->
    <text x="{w - 24}" y="19" text-anchor="end" font-family="{MONO}" font-size="12" font-weight="700" fill="{GOLD}">{pct}%</text>
  </g>"""
        )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Core Engineering Focus">
  <title>Core Engineering Focus</title>
  <style>
    .bar-glow {{ animation: breathe 3.4s ease-in-out infinite; }}
    @keyframes breathe {{ 0%, 100% {{ opacity: 0.88; }} 50% {{ opacity: 1.0; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="barGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{CRIMSON}"/>
      <stop offset="55%" stop-color="#c97236"/>
      <stop offset="100%" stop-color="{GOLD}"/>
    </linearGradient>
  </defs>

  <rect x="0" y="0" width="{w}" height="{h}" rx="5" fill="{SURFACE}" stroke="{BORDER_DIM}" stroke-width="1"/>
  <rect x="1" y="1" width="{w - 2}" height="2" fill="url(#barGrad)" fill-opacity="0.7"/>
  {corner_brackets(w, h, size=9, color=GOLD_DIM, inset=1)}
  {''.join(rows_svg)}
</svg>
"""
    save_svg("focus.svg", svg)


# ---------------------------------------------------------------------------
# 4. Tech Stack Inventory Card (Categorized Warm Noir Matrix)
# ---------------------------------------------------------------------------
def make_inventory_card() -> None:
    w = 900
    start_x = 166
    max_x = w - 24
    groups = [
        ("LANGUAGES", GOLD, ["Go", "TypeScript", "JavaScript", "Python", "SQL / PLpgSQL", "Bash"]),
        ("BACKEND & DATA", CRIMSON_BRIGHT, ["Gin", "gRPC / Protobuf", "PostgreSQL", "Redis Lua", "Redpanda / Kafka", "Asynq", "Supabase"]),
        ("CLOUD & DEVOPS", GOLD, ["Docker Distroless", "Kubernetes HPA", "AWS EC2 / VPC / S3", "Caddy", "GitHub Actions", "OpenTelemetry", "Prometheus"]),
        ("APPS & TOOLING", CRIMSON_BRIGHT, ["React Native", "Expo Router", "Electron", "Node.js", "Chrome MV3", "SQLite", "k6 Load Test", "Linux / Git"]),
    ]

    rows_svg = []
    cur_y = 22
    for g_idx, (cat, dot_col, items) in enumerate(groups):
        if g_idx > 0:
            rows_svg.append(
                f'  <line x1="24" y1="{cur_y - 10}" x2="{w - 24}" y2="{cur_y - 10}" stroke="{BORDER_DIM}" stroke-width="1" stroke-opacity="0.6"/>'
            )
        rows_svg.append(
            f'  <text x="24" y="{cur_y + 18}" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{GOLD_DIM}" letter-spacing="1.4">{escape(cat)}</text>'
        )
        cx = start_x
        row_y = cur_y
        for item in items:
            pill_w = int(len(item) * 6.9 + 28)
            if cx + pill_w > max_x:
                cx = start_x
                row_y += 34
            rows_svg.append(
                f"""  <g transform="translate({cx}, {row_y})">
    <rect x="0" y="0" width="{pill_w}" height="26" rx="3" fill="{SURFACE_RAISED}" stroke="{BORDER_DIM}" stroke-width="1"/>
    <circle cx="11" cy="13" r="2.5" fill="{dot_col}"/>
    <text x="20" y="17" font-family="{MONO}" font-size="11" fill="{TEXT_PRIMARY}">{escape(item)}</text>
  </g>"""
            )
            cx += pill_w + 8
        cur_y = row_y + 46

    h = cur_y + 8
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Technology Stack Inventory">
  <title>Technology Stack Inventory</title>
  <rect x="0" y="0" width="{w}" height="{h}" rx="5" fill="{SURFACE}" stroke="{BORDER_DIM}" stroke-width="1"/>
  {corner_brackets(w, h, size=9, color=GOLD_DIM, inset=1)}
  {''.join(rows_svg)}
</svg>
"""
    save_svg("inventory.svg", svg)


# ---------------------------------------------------------------------------
# 5. Clickable Flagship Project Cards (2-column Grid)
# ---------------------------------------------------------------------------
def make_project_card(
    filename: str,
    category: str,
    title: str,
    line1: str,
    line2: str,
    highlight: str,
    tags: list[str],
    delay: float = 0.0,
) -> None:
    w, h = 450, 214
    pad = 4
    cw, ch = w - pad * 2, h - pad * 2
    clip_id = f"pclip-{filename.replace('.', '-')}"

    # Render compact tech pills
    pills = []
    px = pad + 22
    py = pad + 136
    for tag in tags:
        pw = int(len(tag) * 6.4 + 18)
        pills.append(
            f'<rect x="{px}" y="{py}" width="{pw}" height="22" rx="2.5" fill="{SURFACE_RAISED}" stroke="{BORDER_DIM}" stroke-width="1"/>'
            f'<text x="{px + pw / 2}" y="{py + 14.5}" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{TEXT_SECONDARY}">{escape(tag)}</text>'
        )
        px += pw + 7

    bx0, by0 = pad + 1, pad + 1
    bx1, by1 = w - pad - 1, h - pad - 1
    bsz = 8
    c_brackets = (
        f'<path d="M{bx0} {by0 + bsz}V{by0}H{bx0 + bsz} '
        f'M{bx1 - bsz} {by0}H{bx1}V{by0 + bsz} '
        f'M{bx0} {by1 - bsz}V{by1}H{bx0 + bsz} '
        f'M{bx1 - bsz} {by1}H{bx1}V{by1 - bsz}" '
        f'fill="none" stroke="{GOLD}" stroke-width="1.5" stroke-linecap="square"/>'
    )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
  <title>{escape(title)} — {escape(category)}</title>
  <style>
    .card-shine {{ animation: cshine 6.4s ease-in-out {delay:.2f}s infinite; }}
    @keyframes cshine {{
      0%, 66% {{ transform: translateX(-90px); opacity: 0; }}
      74% {{ opacity: 0.75; }}
      95% {{ transform: translateX({w + 90}px); opacity: 0.75; }}
      100% {{ transform: translateX({w + 90}px); opacity: 0; }}
    }}
    .live-dot {{ animation: lpulse 2.4s ease-in-out {delay:.2f}s infinite; }}
    @keyframes lpulse {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <clipPath id="{clip_id}">
      <rect x="{pad + 1}" y="{pad + 1}" width="{cw - 2}" height="{ch - 2}" rx="5"/>
    </clipPath>
    <linearGradient id="top-{clip_id}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{CRIMSON_BRIGHT}"/>
      <stop offset="50%" stop-color="{GOLD}"/>
      <stop offset="100%" stop-color="{CRIMSON}"/>
    </linearGradient>
  </defs>

  <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" rx="5" fill="{SURFACE}" stroke="{BORDER_CRIMSON}" stroke-width="1"/>
  <rect x="{pad + 1}" y="{pad + 1}" width="{cw - 2}" height="3" rx="1" fill="url(#top-{clip_id})"/>

  <!-- Subtle animated spotlight sheen -->
  <g clip-path="url(#{clip_id})">
    <g class="card-shine">
      <polygon points="0,{pad} 32,{pad} -18,{h - pad} -50,{h - pad}" fill="{GOLD_BRIGHT}" fill-opacity="0.09"/>
    </g>
  </g>

  {c_brackets}

  <!-- Category header -->
  <circle cx="{pad + 27}" cy="{pad + 27}" r="3.2" fill="{GOLD}" class="live-dot"/>
  <text x="{pad + 38}" y="{pad + 30.5}" font-family="{MONO}" font-size="10" font-weight="700" fill="{GOLD}" letter-spacing="1.6">{escape(category)}</text>

  <!-- Project Title -->
  <text x="{pad + 22}" y="{pad + 61}" font-family="{SANS}" font-size="20" font-weight="700" fill="{TEXT_PRIMARY}">{escape(title)}</text>

  <!-- Concise architectural summary -->
  <text x="{pad + 22}" y="{pad + 84}" font-family="{SANS}" font-size="12" fill="{TEXT_SECONDARY}">{escape(line1)}</text>
  <text x="{pad + 22}" y="{pad + 101}" font-family="{SANS}" font-size="12" fill="{TEXT_SECONDARY}">{escape(line2)}</text>

  <!-- Proof / engineering highlight strip -->
  <text x="{pad + 22}" y="{pad + 123}" font-family="{MONO}" font-size="10.5" font-weight="600" fill="{GOLD_BRIGHT}">&#x25C6; {escape(highlight)}</text>

  <!-- Tech tags -->
  {''.join(pills)}

  <!-- Footer bar -->
  <line x1="{pad + 22}" y1="{pad + 172}" x2="{w - pad - 22}" y2="{pad + 172}" stroke="{BORDER_DIM}" stroke-width="1"/>
  <text x="{pad + 22}" y="{pad + 191}" font-family="{MONO}" font-size="10" fill="{TEXT_MUTED}">github.com/Inf-R/{escape(title.replace(' ', '_'))}</text>
  <text x="{w - pad - 22}" y="{pad + 191}" text-anchor="end" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{GOLD}">VIEW REPO &#x2197;</text>
</svg>
"""
    save_svg(filename, svg)


# ---------------------------------------------------------------------------
# 6. Animated Curtain-Call Footer
# ---------------------------------------------------------------------------
def make_footer() -> None:
    w, h = 900, 74
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Thank you for visiting Inf-R">
  <title>Thank you for visiting Inf-R</title>
  <style>
    .glow {{ animation: fglow 3.2s ease-in-out infinite; }}
    @keyframes fglow {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="fline" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{CRIMSON}" stop-opacity="0"/>
      <stop offset="25%" stop-color="{CRIMSON}" stop-opacity="0.8"/>
      <stop offset="50%" stop-color="{GOLD}" stop-opacity="0.95"/>
      <stop offset="75%" stop-color="{CRIMSON}" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="{CRIMSON}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect x="0" y="0" width="{w}" height="{h}" rx="4" fill="{SURFACE}" stroke="{BORDER_DIM}" stroke-width="1"/>
  {corner_brackets(w, h, size=8, color=GOLD_DIM, inset=1)}

  <line x1="60" y1="22" x2="{w - 60}" y2="22" stroke="url(#fline)" stroke-width="1.2"/>
  <g class="glow">
    <polygon points="{w / 2},16 {w / 2 + 6},22 {w / 2},28 {w / 2 - 6},22" fill="{GOLD}"/>
  </g>

  <text x="{w / 2}" y="47" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="700" fill="{TEXT_PRIMARY}" letter-spacing="2.6">CURTAIN CALL  ·  THANKS FOR STOPPING BY</text>
  <text x="{w / 2}" y="63" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{TEXT_MUTED}" letter-spacing="1.4">Inf-R  //  WARM NOIR EDITION  ·  BUILT WITH PYTHON &amp; SVG</text>
</svg>
"""
    save_svg("footer.svg", svg)


def main() -> None:
    print("Generating Warm Noir animated SVG assets...")

    # Primary navigation buttons (centered vertical stack + paired secondary row)
    make_nav_button("btn-stack.svg", "ARCHITECTURE & STACK", "02", width=440, delay=0.0)
    make_nav_button("btn-projects.svg", "SELECTED ENGINEERING", "03", width=440, delay=0.55)
    make_nav_button("btn-stats.svg", "TELEMETRY & STATS", "04", width=440, delay=1.10)
    make_nav_button("btn-play.svg", "PLAY CONNECT FOUR", "05", width=440, delay=1.65, accent=CRIMSON_BRIGHT)
    make_nav_button("btn-repos.svg", "ALL REPOS", width=218, height=50, delay=2.10, compact=True)
    make_nav_button("btn-contact.svg", "CONTACT", width=218, height=50, delay=2.45, compact=True)

    # Section headers
    make_section_header("h-about.svg", "01", "PROFILE", "ACT I · PROLOGUE")
    make_section_header("h-stack.svg", "02", "ARCHITECTURE & STACK", "ACT II · CRAFT")
    make_section_header("h-projects.svg", "03", "SELECTED ENGINEERING", "ACT III · PORTFOLIO")
    make_section_header("h-stats.svg", "04", "TELEMETRY & ACTIVITY", "ACT IV · METRICS")
    make_section_header("h-play.svg", "05", "CONNECT FOUR · WARM NOIR", "ACT V · INTERACTIVE STAGE")
    make_section_header("h-contact.svg", "06", "DISPATCH & LINKS", "ACT VI · CONTACT")

    # Core focus bars & inventory
    make_focus_bars()
    make_inventory_card()

    # 4 Flagship professional project cards
    make_project_card(
        filename="card-assetflow.svg",
        category="DISTRIBUTED SYSTEMS",
        title="AssetFlow",
        line1="Event-driven media & document processing microservices in Go.",
        line2="Direct-to-S3 presigned URLs, gRPC contracts, and DLQ isolation.",
        highlight="gRPC · Redpanda/Kafka · OpenTelemetry · K8s HPA",
        tags=["Go", "gRPC", "Kafka", "AWS S3", "OTel", "Docker"],
        delay=0.0,
    )
    make_project_card(
        filename="card-blitzgate.svg",
        category="HIGH-CONCURRENCY BACKEND",
        title="BlitzGate",
        line1="Flash-sale ticketing & reliable webhook delivery engine in Go.",
        line2="Redis Lua rate limiting, HMAC anti-replay signing, and CI/CD.",
        highlight="500 VUs · 0% Overselling · 7.94ms p95 Latency",
        tags=["Go", "PostgreSQL", "Redis Lua", "Asynq", "k6"],
        delay=1.2,
    )
    make_project_card(
        filename="card-antriyuk.svg",
        category="REALTIME MOBILE PLATFORM",
        title="AntriYuk",
        line1="Multi-role realtime digital queue platform for UMKM businesses.",
        line2="Atomic anti-duplicate RPCs, RLS security, and offline SQLite.",
        highlight="Expo Router · Strict TS · Supabase RLS · TTS & QR",
        tags=["TypeScript", "React Native", "Expo", "Supabase", "SQLite"],
        delay=2.4,
    )
    make_project_card(
        filename="card-icarus.svg",
        category="DESKTOP & BROWSER ENGINE",
        title="Icarus DM",
        line1="High-speed multi-connection desktop download manager for large files.",
        line2="Dynamic segment splitting, SHA-256 verification, and Chrome MV3.",
        highlight="Dynamic Segments · Real-Time Graph · SHA-256",
        tags=["Electron", "Node.js", "JavaScript", "Chrome MV3"],
        delay=3.6,
    )

    # Contact buttons (1x4 compact row)
    make_nav_button("btn-github.svg", "GITHUB", width=210, height=50, delay=0.0, compact=True)
    make_nav_button("btn-email.svg", "EMAIL", width=210, height=50, delay=0.5, compact=True)
    make_nav_button("btn-linkedin.svg", "LINKEDIN", width=210, height=50, delay=1.0, compact=True)
    make_nav_button("btn-repos-sm.svg", "REPOSITORIES", width=210, height=50, delay=1.5, compact=True)

    # Footer
    make_footer()
    print("All SVG assets generated successfully!")


if __name__ == "__main__":
    main()
