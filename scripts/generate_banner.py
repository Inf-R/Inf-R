#!/usr/bin/env python3
"""
Persona 3 Reload (S.E.E.S. / Dark Hour) Dot-Matrix Animated Banner Generator for Inf-R.

Produces a seamless looping animated GIF (and static preview PNG) featuring:
- Procedural Dark Hour moonlit bay scene with radiant Full Moon & drifting clouds
- Distant Tartarus spire & Tatsumi Port Island coastal silhouette along the horizon
- Rippling electric-blue water mirroring the moon & skyline with animated glints
- Rising luminous cyan energy shards / motes looping seamlessly
- Ordered 4x4 Bayer dithering + quantized palette + circular dot-matrix LED grid
- Dreamy haze and multi-radius bloom glow (inspired by @dwcminh.ascii / lakeside.py)
- Slanted Persona 3 Reload S.E.E.S. HUD overlay tailored for Inf-R

Usage:
    python scripts/generate_banner.py
"""

from __future__ import annotations

import math
import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets" / "p3r"

PW, PH = 160, 56          # Dot-matrix logical grid (widescreen ~2.86:1)
SCALE = 5                 # Pixel size per dot cell -> 800 x 280 final banner
W, H = PW * SCALE, PH * SCALE

FPS = 10                  # Smooth ambient loop, compact for GitHub Camo (< 3.5 MB)
LOOP_SECONDS = 4.8        # Seamless loop duration
NUM_FRAMES = int(round(FPS * LOOP_SECONDS))  # 48 frames

NUM_SHARDS = 48
PALETTE_COLORS = 96       # Unified P3R palette + index 96 reserved for delta transparency

HUD_TAG = "S.E.E.S. // DARK HOUR"
HUD_NAME = "Inf-R"
HUD_TAGLINE = "Backend & Distributed Systems  |  Go · TypeScript · Cloud"


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            r"C:\Windows\Fonts\consolab.ttf",
            r"C:\Windows\Fonts\CascadiaMono.ttf",
            r"C:\Windows\Fonts\consola.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\consola.ttf",
            r"C:\Windows\Fonts\CascadiaMono.ttf",
            r"C:\Windows\Fonts\lucon.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        ]
    )
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def build_bayer_grid(ph: int, pw: int) -> np.ndarray:
    bayer4 = (
        np.array(
            [
                [0, 8, 2, 10],
                [12, 4, 14, 6],
                [3, 11, 1, 9],
                [15, 7, 13, 5],
            ],
            dtype=np.float32,
        )
        / 16.0
    )
    return np.tile(bayer4, (ph // 4 + 1, pw // 4 + 1))[:ph, :pw]


def build_dot_mask(ph: int, pw: int, scale: int) -> np.ndarray:
    """Circular glowing dot-matrix LED aperture per cell."""
    cy, cx = np.mgrid[0:scale, 0:scale].astype(np.float32)
    center = (scale - 1) / 2.0
    dist = np.sqrt((cx - center) ** 2 + (cy - center) ** 2)
    cell = np.clip(1.0 - np.clip((dist - scale * 0.34) / (scale * 0.21), 0.0, 1.0), 0.09, 1.0)
    return np.tile(cell, (ph, pw))[..., None]


def build_skyline_height(pw: int) -> np.ndarray:
    """Build Tatsumi Port Island bridge + distant Tartarus spire silhouette."""
    x = np.linspace(0.0, 1.0, pw, dtype=np.float32)
    h = np.full(pw, 0.015, dtype=np.float32)

    # Distant coastal hills & harbor blocks (left side)
    h += 0.045 * np.exp(-(((x - 0.14) / 0.11) ** 2))
    h += 0.032 * np.exp(-(((x - 0.86) / 0.12) ** 2))

    # Port Island bridge towers on left-mid
    for bx, bw, bh in [(0.19, 0.008, 0.11), (0.31, 0.008, 0.10)]:
        h = np.maximum(h, bh * (np.abs(x - bx) < bw))
    # Bridge suspension cable catenary between towers
    in_span = (x >= 0.19) & (x <= 0.31)
    span_t = (x - 0.25) / 0.06
    cable = np.where(in_span, 0.055 + 0.042 * (span_t ** 2), 0.0)
    h = np.maximum(h, cable)

    # Tartarus jagged dark tower rising near x = 0.48 (iconic P3 silhouette)
    tx = np.abs(x - 0.47)
    spire = (
        0.24 * np.exp(-((tx / 0.022) ** 2))
        + 0.14 * np.exp(-((tx / 0.048) ** 2))
        + 0.06 * (tx < 0.065) * (0.5 + 0.5 * np.sin(x * 160.0))
    )
    h = np.maximum(h, spire)

    # Right harbor buildings
    for bx, bw, bh in [(0.81, 0.014, 0.08), (0.85, 0.018, 0.11), (0.90, 0.014, 0.07)]:
        h = np.maximum(h, bh * (np.abs(x - bx) < bw))

    return h


def init_shards(seed: int = 33, count: int = NUM_SHARDS) -> dict[str, np.ndarray]:
    """Initialize seamless-looping luminous Persona cyan/blue energy shards."""
    rng = np.random.default_rng(seed)
    return {
        "x0": rng.uniform(0.06, 0.94, size=count).astype(np.float32),
        "y0": rng.uniform(0.0, 1.0, size=count).astype(np.float32),
        "cycles": rng.choice(np.array([1.0, 1.0, 1.0, 2.0], dtype=np.float32), size=count),
        "sway_amp": rng.uniform(0.006, 0.022, size=count).astype(np.float32),
        "sway_phase": rng.uniform(0.0, 2.0 * math.pi, size=count).astype(np.float32),
        "twinkle_freq": rng.choice(np.array([1.0, 2.0, 3.0], dtype=np.float32), size=count),
        "twinkle_phase": rng.uniform(0.0, 2.0 * math.pi, size=count).astype(np.float32),
        "radius": rng.uniform(0.0045, 0.0095, size=count).astype(np.float32),
        "bright": rng.uniform(0.60, 1.35, size=count).astype(np.float32),
        "is_white": rng.random(count) > 0.62,
    }


def init_stars(seed: int = 7, count: int = 44) -> dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    return {
        "x": rng.uniform(0.02, 0.98, size=count).astype(np.float32),
        "y": rng.uniform(0.03, 0.48, size=count).astype(np.float32),
        "freq": rng.choice(np.array([1.0, 2.0], dtype=np.float32), size=count),
        "phase": rng.uniform(0.0, 2.0 * math.pi, size=count).astype(np.float32),
        "bright": rng.uniform(0.35, 0.90, size=count).astype(np.float32),
    }


def render_frame(
    frame_idx: int,
    nx: np.ndarray,
    ny: np.ndarray,
    bayer: np.ndarray,
    dot_mask: np.ndarray,
    skyline_h: np.ndarray,
    shards: dict[str, np.ndarray],
    stars: dict[str, np.ndarray],
    fonts: tuple[ImageFont.ImageFont, ImageFont.ImageFont, ImageFont.ImageFont],
) -> Image.Image:
    phase = frame_idx / NUM_FRAMES            # [0, 1)
    tau = 2.0 * math.pi * phase               # [0, 2pi)
    t_sec = phase * LOOP_SECONDS
    aspect = PW / PH

    horizon_row = int(PH * 0.56)
    horizon_y = horizon_row / PH

    # -----------------------------------------------------------------------
    # 1. Midnight Dark Hour Sky (Deep Navy -> Electric Cobalt Horizon Glow)
    # -----------------------------------------------------------------------
    sky_t = np.clip(ny / horizon_y, 0.0, 1.0)
    sky_top = np.array([0.020, 0.045, 0.125], dtype=np.float32)
    sky_mid = np.array([0.035, 0.125, 0.320], dtype=np.float32)
    sky_hor = np.array([0.060, 0.340, 0.640], dtype=np.float32)

    img = (
        sky_top * ((1.0 - sky_t) ** 1.4)[..., None]
        + sky_mid * (2.0 * sky_t * (1.0 - sky_t))[..., None]
        + sky_hor * (sky_t ** 2.2)[..., None]
    )

    # Diagonal P3R ethereal aurora / moonlight shafts cutting across the sky
    shaft1 = np.exp(-(((nx - 0.68 + (ny - 0.24) * 0.42) / 0.16) ** 2)) * (0.20 + 0.05 * math.sin(tau))
    shaft2 = np.exp(-(((nx - 0.30 + (ny - 0.35) * 0.35) / 0.20) ** 2)) * (0.12 + 0.04 * math.cos(tau))
    img += (shaft1 + shaft2)[..., None] * np.array([0.10, 0.58, 0.98], dtype=np.float32)

    # Subtle drifting nocturnal clouds (seamless periodic wave)
    c1 = np.sin(nx * 2.0 * math.pi * 2.0 - tau + ny * 9.0) * np.cos(nx * 2.0 * math.pi * 1.0 + ny * 5.0)
    c2 = np.sin(nx * 2.0 * math.pi * 3.0 - tau * 2.0 + ny * 14.0)
    cloud = np.clip((c1 * 0.55 + c2 * 0.30 - 0.15) * (1.0 - sky_t) * np.clip(ny * 4.0, 0.0, 1.0), 0.0, 1.0)
    img += cloud[..., None] * np.array([0.08, 0.28, 0.55], dtype=np.float32) * 0.55

    # Twinkling stars in upper sky
    for i in range(len(stars["x"])):
        sx, sy = stars["x"][i], stars["y"][i]
        tw = 0.5 + 0.5 * math.sin(tau * stars["freq"][i] + stars["phase"][i])
        d2 = ((nx - sx) * aspect) ** 2 + (ny - sy) ** 2
        st = np.exp(-d2 / (0.0055 ** 2)) * stars["bright"][i] * tw
        img += st[..., None] * np.array([0.70, 0.92, 1.0], dtype=np.float32)

    # -----------------------------------------------------------------------
    # 2. Radiant Full Moon (Iconic Persona 3 Dark Hour centerpiece)
    # -----------------------------------------------------------------------
    moon_x = 0.68 + 0.008 * math.sin(tau)
    moon_y = 0.25 + 0.006 * math.cos(tau)
    moon_d = np.sqrt(((nx - moon_x) * aspect) ** 2 + (ny - moon_y) ** 2)
    moon_r = 0.125
    moon_pulse = 0.95 + 0.05 * math.sin(tau * 2.0)

    # Outer cyan/cobalt corona + subtle Dark Hour halo
    corona_outer = np.exp(-((moon_d / 0.52) ** 2)) * 0.42 * moon_pulse
    corona_inner = np.exp(-((moon_d / 0.24) ** 2)) * 0.68 * moon_pulse
    img += corona_outer[..., None] * np.array([0.08, 0.52, 0.98], dtype=np.float32)
    img += corona_inner[..., None] * np.array([0.36, 0.88, 1.00], dtype=np.float32)

    # Crisp moon disc with subtle lunar maria shading
    moon_mask = np.clip((moon_r - moon_d) / 0.018, 0.0, 1.0)
    maria = 0.90 + 0.10 * np.sin(nx * 52.0 + ny * 34.0) * np.cos(nx * 36.0 - ny * 48.0)
    moon_col = np.array([0.92, 0.98, 1.00], dtype=np.float32) * maria[..., None]
    # Subtle pale cyan-lime Dark Hour rim tint around moon edge
    moon_rim = np.exp(-(((moon_d - moon_r) / 0.025) ** 2)) * 0.55
    img = img * (1.0 - moon_mask[..., None]) + moon_col * moon_mask[..., None]
    img += moon_rim[..., None] * np.array([0.62, 0.98, 0.95], dtype=np.float32)

    # -----------------------------------------------------------------------
    # 3. Tartarus Spire & Tatsumi Port Island Horizon Silhouette
    # -----------------------------------------------------------------------
    skyline_y = horizon_y - skyline_h[None, :]
    sil_mask = (ny >= skyline_y) & (ny <= horizon_y)
    # Deep indigo silhouette with subtle cyan edge rim from moon
    sil_col = np.array([0.015, 0.035, 0.095], dtype=np.float32)
    img = np.where(sil_mask[..., None], sil_col, img)

    # Faint glowing Tartarus spire pulse & harbor cyan beacons
    spire_beacon = np.exp(-(((nx - 0.47) * aspect) ** 2 + (ny - (horizon_y - 0.24)) ** 2) / (0.018 ** 2))
    img += spire_beacon[..., None] * np.array([0.15, 0.88, 1.0], dtype=np.float32) * (0.65 + 0.35 * math.sin(tau * 2.0))

    # Glowing cyan horizon sheen line
    hor_line = np.exp(-(((ny - horizon_y) / 0.016) ** 2))
    img += hor_line[..., None] * np.array([0.15, 0.78, 1.0], dtype=np.float32) * 0.42

    # -----------------------------------------------------------------------
    # 4. Rippling Dark Hour Bay Water (Mirrored reflection + sparkling path!)
    # -----------------------------------------------------------------------
    wy_idx = np.arange(horizon_row, PH)
    d_water = ((wy_idx - horizon_row) / max(1, PH - horizon_row)).astype(np.float32)[:, None]  # 0..1

    # Base deep electric bay water gradient
    water_far = np.array([0.030, 0.160, 0.380], dtype=np.float32)
    water_near = np.array([0.018, 0.075, 0.210], dtype=np.float32)
    water = water_far * (1.0 - d_water[..., None]) + water_near * d_water[..., None]

    # Mirrored sky/moon/Tartarus with animated horizontal wave wobble
    wx = np.arange(PW, dtype=np.float32)[None, :]
    wobble = (
        1.4 * np.sin(wy_idx[:, None] * 0.95 + tau)
        + 0.9 * np.sin(wy_idx[:, None] * 0.45 - tau * 2.0 + wx * 0.08)
    )
    src_y = np.clip(horizon_row - 1 - np.round((wy_idx[:, None] - horizon_row) * 1.15), 0, horizon_row - 1).astype(int)
    src_x = np.clip(np.round(wx + wobble), 0, PW - 1).astype(int)
    refl = img[src_y, src_x]

    refl_k = 0.62 * (1.0 - 0.55 * d_water)[..., None]
    water = water * (1.0 - refl_k) + refl * refl_k * 0.92

    # Horizontal animated ripple bands
    rip = 0.5 + 0.5 * np.sin(wy_idx[:, None] * 1.85 - tau * 2.0 + np.sin(wx * 0.14 + tau) * 1.6)
    water *= (0.86 + 0.24 * rip)[..., None]

    # Glittering cyan-white moonlight path across the ripples
    wx_norm = wx / PW
    path_spread = 0.055 + d_water * 0.115
    path_env = np.exp(-(((wx_norm - moon_x) / path_spread) ** 2))
    glint_wave = np.sin(wx * 0.55 + wy_idx[:, None] * 2.1 + tau * 2.0) * np.cos(wx * 0.27 - tau)
    sparkle = np.clip((glint_wave - 0.35) / 0.65, 0.0, 1.0) * path_env
    water += (path_env * 0.34)[..., None] * np.array([0.22, 0.85, 1.00], dtype=np.float32)
    water += (sparkle * 0.95)[..., None] * np.array([0.85, 0.98, 1.00], dtype=np.float32)

    img[horizon_row:, :, :] = water

    # -----------------------------------------------------------------------
    # 5. Seamless Rising Luminous Cyan / Blue Persona Energy Shards
    # -----------------------------------------------------------------------
    active_shards = 0
    for i in range(NUM_SHARDS):
        py = (shards["y0"][i] - phase * shards["cycles"][i]) % 1.0
        stage_y = 0.06 + py * 0.86
        fade = math.sin(py * math.pi) ** 0.72
        px = shards["x0"][i] + shards["sway_amp"][i] * math.sin(tau + shards["sway_phase"][i])
        tw = 0.52 + 0.48 * math.sin(tau * shards["twinkle_freq"][i] + shards["twinkle_phase"][i])
        bright = shards["bright"][i] * fade * tw
        if bright > 0.36:
            active_shards += 1
        rad = shards["radius"][i]
        # Slightly vertically elongated crystal shard glow
        d2 = ((nx - px) * aspect * 1.25) ** 2 + ((ny - stage_y) * 0.85) ** 2
        glow = np.exp(-d2 / (rad * rad * 2.3)) * bright
        col = (
            np.array([0.82, 0.97, 1.00], dtype=np.float32)
            if shards["is_white"][i]
            else np.array([0.08, 0.86, 1.00], dtype=np.float32)
        )
        img += glow[..., None] * col

    # -----------------------------------------------------------------------
    # 6. Subtle Vignette + Bayer 4x4 Dithering + Circular Dot-Matrix + Bloom
    # -----------------------------------------------------------------------
    vig = 1.0 - 0.34 * (((nx - 0.5) * 1.38) ** 2 + ((ny - 0.5) * 1.08) ** 2)
    img = np.clip(img * np.clip(vig, 0.32, 1.0)[..., None], 0.0, 1.0)

    dithered = np.clip(img + (bayer - 0.5)[..., None] * 0.062, 0.0, 1.0)
    quant = np.round(dithered * 15.0) / 15.0

    up = np.repeat(np.repeat(quant, SCALE, axis=0), SCALE, axis=1)
    dotted = up * dot_mask

    raw_pil = Image.fromarray((np.clip(up, 0.0, 1.0) * 255).astype(np.uint8))
    haze = np.array(raw_pil.filter(ImageFilter.GaussianBlur(radius=4)), dtype=np.float32) / 255.0

    shine = np.clip(up - 0.50, 0.0, 1.0) * 1.90
    shine_pil = Image.fromarray((np.clip(shine, 0.0, 1.0) * 255).astype(np.uint8))
    b1 = np.array(shine_pil.filter(ImageFilter.GaussianBlur(radius=3)), dtype=np.float32) / 255.0
    b2 = np.array(shine_pil.filter(ImageFilter.GaussianBlur(radius=9)), dtype=np.float32) / 255.0
    b3 = np.array(shine_pil.filter(ImageFilter.GaussianBlur(radius=19)), dtype=np.float32) / 255.0
    bloom = b1 * 0.45 + b2 * 0.38 + b3 * 0.28

    composed = np.clip(dotted + haze * 0.16 + bloom * 0.86, 0.0, 1.0)
    frame_rgba = Image.fromarray((composed * 255).astype(np.uint8)).convert("RGBA")

    # -----------------------------------------------------------------------
    # 7. Slanted Persona 3 Reload (S.E.E.S. / Dark Hour) HUD Overlay
    # -----------------------------------------------------------------------
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    f_title, f_sub, f_hud = fonts

    # Subtle bottom dark-navy scrim for razor-sharp HUD contrast
    for y in range(H - 58, H):
        alpha = int(195 * ((y - (H - 58)) / 58.0))
        draw.line([(0, y), (W, y)], fill=(5, 11, 24, alpha))
    for y in range(0, 38):
        alpha = int(130 * (1.0 - y / 38.0))
        draw.line([(0, y), (W, y)], fill=(5, 11, 24, alpha))

    # Crisp electric-blue outer hairline + diagonal P3R cyan accent slashes
    draw.rectangle([(0, 0), (W - 1, H - 1)], outline=(0, 118, 255, 170), width=1)
    # Top-left slanted S.E.E.S. badge ribbon
    draw.polygon([(0, 0), (204, 0), (190, 28), (0, 28)], fill=(6, 18, 42, 215))
    draw.polygon([(204, 0), (212, 0), (198, 28), (190, 28)], fill=(0, 229, 255, 235))
    draw.line([(0, 28), (198, 28)], fill=(0, 140, 255, 200), width=1)
    draw.text((16, 8), HUD_TAG, font=f_hud, fill=(242, 248, 255, 240))

    # Top-right slanted Full Moon / Dark Hour timer widget
    draw.polygon([(W - 178, 0), (W, 0), (W, 28), (W - 192, 28)], fill=(6, 18, 42, 215))
    draw.polygon([(W - 186, 0), (W - 178, 0), (W - 192, 28), (W - 200, 28)], fill=(0, 110, 255, 230))
    draw.line([(W - 200, 28), (W, 28)], fill=(0, 229, 255, 190), width=1)
    # Pulsing Full Moon disc icon
    moon_glow_a = int(175 + 80 * (0.5 + 0.5 * math.sin(tau * 2.0)))
    draw.ellipse([(W - 170, 8), (W - 158, 20)], fill=(212, 255, 107, moon_glow_a))
    draw.text((W - 150, 8), f"FULL MOON  {t_sec:05.2f}s", font=f_hud, fill=(242, 248, 255, 235))

    # Bottom-left slanted P3R identity block + role tagline
    draw.polygon([(14, H - 44), (104, H - 44), (94, H - 12), (4, H - 12)], fill=(0, 102, 255, 210))
    draw.polygon([(104, H - 44), (110, H - 44), (100, H - 12), (94, H - 12)], fill=(0, 229, 255, 245))
    draw.text((22, H - 41), HUD_NAME, font=f_title, fill=(246, 251, 255, 255))
    draw.text((120, H - 34), HUD_TAGLINE, font=f_sub, fill=(198, 226, 255, 232))

    # Bottom-right live telemetry (lakeside.py meets P3R)
    hud_right = f"shards {active_shards:02d}   moon 100%   {FPS} fps"
    bbox = draw.textbbox((0, 0), hud_right, font=f_hud)
    tw = bbox[2] - bbox[0]
    draw.text((W - tw - 18, H - 32), hud_right, font=f_hud, fill=(125, 249, 255, 215))

    # Bottom corner cyan tick marks
    draw.line([(0, H - 1), (22, H - 1)], fill=(0, 229, 255, 230), width=2)
    draw.line([(W - 22, H - 1), (W, H - 1)], fill=(0, 229, 255, 230), width=2)

    return Image.alpha_composite(frame_rgba, overlay).convert("RGB")


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    nx = xx / PW
    ny = yy / PH
    bayer = build_bayer_grid(PH, PW)
    dot_mask = build_dot_mask(PH, PW, SCALE)
    skyline_h = build_skyline_height(PW)
    shards = init_shards(seed=33, count=NUM_SHARDS)
    stars = init_stars(seed=7, count=44)
    fonts = (
        load_font(23, bold=True),
        load_font(12, bold=False),
        load_font(11, bold=False),
    )

    print(f"Rendering {NUM_FRAMES} P3R Dark Hour frames ({W}x{H} @ {FPS} fps, {LOOP_SECONDS}s loop)...")
    rgb_frames = [
        render_frame(idx, nx, ny, bayer, dot_mask, skyline_h, shards, stars, fonts)
        for idx in range(NUM_FRAMES)
    ]

    preview_path = ASSETS_DIR / "banner-preview.png"
    rgb_frames[NUM_FRAMES // 4].save(preview_path, optimize=True)

    # Shared global P3R palette across sampled frames -> zero color flicker
    sample_indices = np.linspace(0, NUM_FRAMES - 1, 6, dtype=int)
    sample_strip = Image.new("RGB", (W, H * len(sample_indices)))
    for i, f_idx in enumerate(sample_indices):
        sample_strip.paste(rgb_frames[int(f_idx)], (0, i * H))
    global_pal = sample_strip.quantize(colors=PALETTE_COLORS, method=Image.Quantize.MEDIANCUT)
    palette_data = global_pal.getpalette()
    trans_idx = PALETTE_COLORS

    pal_arrays = [
        np.array(f.quantize(palette=global_pal, dither=Image.Dither.NONE), dtype=np.uint8)
        for f in rgb_frames
    ]

    # Delta-frame transparency compression for small, fast-loading GitHub GIF
    optimized_frames: list[Image.Image] = []
    for idx, arr in enumerate(pal_arrays):
        delta = arr if idx == 0 else np.where(arr == pal_arrays[idx - 1], trans_idx, arr).astype(np.uint8)
        im = Image.fromarray(delta, mode="P")
        im.putpalette(palette_data)
        im.info["transparency"] = trans_idx
        optimized_frames.append(im)

    gif_path = ASSETS_DIR / "banner.gif"
    duration_ms = int(round(1000 / FPS))
    optimized_frames[0].save(
        gif_path,
        save_all=True,
        append_images=optimized_frames[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
        disposal=1,
        transparency=trans_idx,
    )

    size_mb = gif_path.stat().st_size / (1024 * 1024)
    print(f"Saved P3R animated banner: {gif_path} ({size_mb:.2f} MB)")
    print(f"Saved static preview     : {preview_path}")


if __name__ == "__main__":
    main()
