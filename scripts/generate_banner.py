#!/usr/bin/env python3
"""
Warm Noir / Theatrical Dot-Matrix Animated Banner Generator for Inf-R GitHub README.

Produces a seamless looping animated GIF (and static preview PNG) featuring:
- Procedural theatrical stage lighting with gently swaying warm golden spotlights
- Draped velvet crimson curtains with subtle breathing motion and golden rim light
- Floating golden stage dust motes with seamless periodic wrap-around
- Ordered 4x4 Bayer dithering + quantized palette + circular dot-matrix LED/CRT grid
- Dreamy haze and multi-radius bloom glow (inspired by @dwcminh.ascii / lakeside.py)
- Minimalist terminal HUD overlay tailored for Inf-R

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
ASSETS_DIR = ROOT_DIR / "assets"

PW, PH = 160, 56          # Dot-matrix logical grid (widescreen ~2.86:1)
SCALE = 5                 # Pixel size per dot cell -> 800 x 280 final banner
W, H = PW * SCALE, PH * SCALE

FPS = 10                  # Silky ambient loop, compact for GitHub Camo (< 4 MB)
LOOP_SECONDS = 4.8        # Seamless loop duration
NUM_FRAMES = int(round(FPS * LOOP_SECONDS))  # 48 frames

NUM_MOTES = 50
PALETTE_COLORS = 96       # Rich Warm Noir palette + index 96 reserved for delta transparency

# HUD text customization
HUD_TOP_LEFT = "Inf-R // README.md"
HUD_NAME = "Inf-R"
HUD_TAGLINE = "Backend & Distributed Systems  |  Go · TypeScript · Cloud"


def load_monospace_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Locate a crisp monospace font across Windows / Linux / macOS."""
    candidates = [
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\CascadiaMono.ttf",
        r"C:\Windows\Fonts\lucon.ttf",
        r"C:\Windows\Fonts\cour.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
        "/System/Library/Fonts/Menlo.ttc",
    ]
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
    """Circular glowing dot-matrix aperture mask per cell."""
    cy, cx = np.mgrid[0:scale, 0:scale].astype(np.float32)
    center = (scale - 1) / 2.0
    dist = np.sqrt((cx - center) ** 2 + (cy - center) ** 2)
    # Bright crisp dot core with soft dark spacing between LEDs
    cell = np.clip(1.0 - np.clip((dist - scale * 0.34) / (scale * 0.21), 0.0, 1.0), 0.09, 1.0)
    return np.tile(cell, (ph, pw))[..., None]


def init_motes(seed: int = 42, count: int = NUM_MOTES) -> dict[str, np.ndarray]:
    """Initialize seamless-looping golden dust motes."""
    rng = np.random.default_rng(seed)
    return {
        "x0": rng.uniform(0.16, 0.84, size=count).astype(np.float32),
        "y0": rng.uniform(0.0, 1.0, size=count).astype(np.float32),
        # Integer vertical cycles per loop guarantees 100% seamless wrap
        "cycles": rng.choice(np.array([1, 1, 1, 2], dtype=np.float32), size=count),
        "sway_amp": rng.uniform(0.008, 0.028, size=count).astype(np.float32),
        "sway_phase": rng.uniform(0.0, 2.0 * math.pi, size=count).astype(np.float32),
        "twinkle_freq": rng.choice(np.array([1.0, 2.0, 3.0], dtype=np.float32), size=count),
        "twinkle_phase": rng.uniform(0.0, 2.0 * math.pi, size=count).astype(np.float32),
        "radius": rng.uniform(0.0045, 0.0095, size=count).astype(np.float32),
        "base_bright": rng.uniform(0.55, 1.25, size=count).astype(np.float32),
    }


def render_frame(
    frame_idx: int,
    nx: np.ndarray,
    ny: np.ndarray,
    bayer: np.ndarray,
    dot_mask: np.ndarray,
    motes: dict[str, np.ndarray],
    fonts: tuple[ImageFont.ImageFont, ImageFont.ImageFont, ImageFont.ImageFont],
) -> Image.Image:
    phase = frame_idx / NUM_FRAMES            # [0, 1)
    tau = 2.0 * math.pi * phase               # [0, 2pi)
    t_sec = phase * LOOP_SECONDS

    # Gentle spotlight pendulum sway (in normalized x shift & display degrees)
    sway_deg = 3.6 * math.sin(tau)
    sway_shift = 0.055 * math.sin(tau)
    sec_sway = 0.035 * math.sin(tau + 1.1)
    pulse = 0.94 + 0.06 * math.sin(tau * 2.0)

    # 1. Base obsidian noir backdrop
    img = np.zeros((PH, PW, 3), dtype=np.float32)
    img[:, :, 0] = 0.038
    img[:, :, 1] = 0.022
    img[:, :, 2] = 0.028

    # Subtle background architectural theater proscenium arches
    arch_dist = np.abs(nx - 0.50)
    arch1 = np.exp(-((arch_dist - 0.19) / 0.012) ** 2) * (ny > 0.16) * (ny < 0.78)
    arch2 = np.exp(-((arch_dist - 0.28) / 0.010) ** 2) * (ny > 0.12) * (ny < 0.78)
    # Soft vaulted curve connecting top of inner arch
    vault_y = 0.22 + 0.45 * ((nx - 0.50) ** 2)
    vault = np.exp(-((ny - vault_y) / 0.016) ** 2) * (arch_dist < 0.22)
    img += (arch1 * 0.45 + arch2 * 0.25 + vault * 0.35)[..., None] * np.array(
        [0.24, 0.12, 0.06], dtype=np.float32
    )

    # 2. Warm theatrical golden spotlights descending from top-center
    # Main hero beam pivots from (0.50, -0.05) toward floor
    beam_center = 0.50 + sway_shift * (ny + 0.08)
    dx_main = (nx - beam_center) / (0.085 + ny * 0.30)
    beam_main = np.exp(-(dx_main ** 2) * 2.35) * (1.0 - ny * 0.24) * pulse

    # Secondary crossed shafts for cinematic theatrical depth
    dx_l = (nx - (0.37 - sec_sway * ny + ny * 0.11)) / (0.052 + ny * 0.18)
    beam_l = np.exp(-(dx_l ** 2) * 3.1) * 0.42 * (1.0 - ny * 0.32)

    dx_r = (nx - (0.63 + sec_sway * ny - ny * 0.11)) / (0.052 + ny * 0.18)
    beam_r = np.exp(-(dx_r ** 2) * 3.1) * 0.42 * (1.0 - ny * 0.32)

    # Top overhead stage rig fixture halo
    lamp = np.exp(-(((nx - 0.50) / 0.11) ** 2 + ((ny - 0.01) / 0.12) ** 2)) * (1.05 * pulse)

    light = np.clip(beam_main * 0.88 + beam_l + beam_r + lamp, 0.0, 1.55)

    gold_col = np.array([1.00, 0.74, 0.34], dtype=np.float32)
    hot_col = np.array([1.00, 0.94, 0.78], dtype=np.float32)
    img += light[..., None] * gold_col * 0.60
    img += np.clip(light - 0.68, 0.0, 1.0)[..., None] * hot_col * 0.74

    # 3. Stage floor (bottom 22%) with warm golden reflection pool & plank texture
    floor_y = 0.78
    floor_mask = np.clip((ny - floor_y) / 0.026, 0.0, 1.0)
    pool_cx = 0.50 + sway_shift * 0.92
    pool = np.exp(-(((nx - pool_cx) / 0.22) ** 2 + ((ny - 0.855) / 0.075) ** 2)) * pulse
    # Perspective stage floorboards
    planks = 0.84 + 0.16 * np.sin(ny * 98.0) * (0.75 + 0.25 * np.cos((nx - 0.5) * 28.0))
    # Subtle stage horizon sheen line
    horizon = np.exp(-((ny - floor_y) / 0.016) ** 2) * np.exp(-(((nx - pool_cx) / 0.30) ** 2))

    floor_col = np.array([0.075, 0.032, 0.024], dtype=np.float32) * planks[..., None]
    floor_col += pool[..., None] * np.array([0.92, 0.62, 0.24], dtype=np.float32) * 0.82
    floor_col += (pool ** 2)[..., None] * hot_col * 0.42
    floor_col += horizon[..., None] * gold_col * 0.45

    img = img * (1.0 - floor_mask[..., None]) + floor_col * floor_mask[..., None]

    # 4. Velvet crimson curtains (draped left/right + sculpted top valance) with gentle air sway
    curtain_wave = 0.008 * np.sin(tau + ny * 3.2)
    curtain_l_edge = 0.245 - 0.085 * np.sin(ny * math.pi * 0.86) + 0.024 * np.cos(ny * 4.2) + curtain_wave
    curtain_r_edge = 1.0 - (
        0.245 - 0.085 * np.sin(ny * math.pi * 0.86) + 0.024 * np.cos(ny * 4.2) - curtain_wave
    )

    mask_l = np.clip((curtain_l_edge - nx) / 0.042, 0.0, 1.0)
    mask_r = np.clip((nx - curtain_r_edge) / 0.042, 0.0, 1.0)
    curtain_mask = np.maximum(mask_l, mask_r)

    # Rich velvet folds catching moving spotlight
    folds_l = 0.5 + 0.5 * np.sin(nx * 60.0 + ny * 4.2 + 0.35 * math.sin(tau) + np.sin(ny * 3.0))
    folds_r = 0.5 + 0.5 * np.sin((1.0 - nx) * 60.0 + ny * 4.2 - 0.35 * math.sin(tau) + np.sin(ny * 3.0))
    folds = np.where(nx < 0.5, folds_l, folds_r)

    # Golden rim glow along curtain edges (brighter on the side the spotlight leans toward)
    dist_l = np.abs(nx - curtain_l_edge)
    dist_r = np.abs(nx - curtain_r_edge)
    rim_l = np.exp(-((dist_l / 0.032) ** 2)) * (0.68 - 0.18 * math.sin(tau))
    rim_r = np.exp(-((dist_r / 0.032) ** 2)) * (0.68 + 0.18 * math.sin(tau))
    rim = np.maximum(rim_l, rim_r)

    crimson_dark = np.array([0.12, 0.012, 0.022], dtype=np.float32)
    crimson_mid = np.array([0.48, 0.048, 0.068], dtype=np.float32)
    crimson_hi = np.array([0.80, 0.15, 0.11], dtype=np.float32)

    curt_col = crimson_dark * (1.0 - folds[..., None]) + crimson_mid * folds[..., None]
    curt_col += (folds ** 2.2)[..., None] * crimson_hi * (0.32 + 0.44 * (1.0 - ny[..., None]))
    curt_col += rim[..., None] * gold_col * 0.72

    # Scalloped top valance drape (leaving center lamp clear)
    valance_edge = 0.115 + 0.042 * np.abs(np.cos((nx - 0.5) * math.pi * 3.2))
    center_gap = np.clip((np.abs(nx - 0.5) - 0.08) / 0.10, 0.15, 1.0)
    valance_mask = np.clip((valance_edge - ny) / 0.032, 0.0, 1.0) * center_gap
    curtain_mask = np.maximum(curtain_mask, valance_mask * 0.88)

    img = img * (1.0 - curtain_mask[..., None]) + curt_col * curtain_mask[..., None]

    # 5. Seamless rising golden dust motes / stage embers
    aspect = PW / PH
    active_motes = 0
    for i in range(NUM_MOTES):
        py = (motes["y0"][i] - phase * motes["cycles"][i]) % 1.0
        # Map into stage zone [0.06 .. 0.86] with smooth fade near ends
        stage_y = 0.06 + py * 0.82
        edge_fade = math.sin(py * math.pi) ** 0.7
        px = motes["x0"][i] + motes["sway_amp"][i] * math.sin(
            tau + motes["sway_phase"][i]
        )
        twinkle = 0.55 + 0.45 * math.sin(
            tau * motes["twinkle_freq"][i] + motes["twinkle_phase"][i]
        )
        # Motes glow brighter when inside the spotlight cone
        in_beam = math.exp(-(((px - (0.50 + sway_shift * stage_y)) / (0.14 + stage_y * 0.25)) ** 2) * 1.6)
        bright = motes["base_bright"][i] * edge_fade * twinkle * (0.45 + 0.85 * in_beam)
        if bright > 0.28:
            active_motes += 1
        rad = motes["radius"][i]
        d2 = ((nx - px) * aspect) ** 2 + (ny - stage_y) ** 2
        mote = np.exp(-d2 / (rad * rad * 2.4)) * bright
        img += mote[..., None] * np.array([1.0, 0.87, 0.54], dtype=np.float32)

    # 6. Gentle noir vignette
    vig = 1.0 - 0.40 * (((nx - 0.5) * 1.42) ** 2 + ((ny - 0.5) * 1.08) ** 2)
    img = np.clip(img * np.clip(vig, 0.28, 1.0)[..., None], 0.0, 1.0)

    # 7. Ordered 4x4 Bayer dithering + quantized palette -> dot-matrix LED grid
    dithered = np.clip(img + (bayer - 0.5)[..., None] * 0.065, 0.0, 1.0)
    quant = np.round(dithered * 15.0) / 15.0

    up = np.repeat(np.repeat(quant, SCALE, axis=0), SCALE, axis=1)
    dotted = up * dot_mask

    # 8. Soft dreamy haze + multi-radius bloom glow (lakeside.py signature technique)
    raw_pil = Image.fromarray((np.clip(up, 0.0, 1.0) * 255).astype(np.uint8))
    haze = np.array(raw_pil.filter(ImageFilter.GaussianBlur(radius=4)), dtype=np.float32) / 255.0

    shine = np.clip(up - 0.52, 0.0, 1.0) * 1.85
    shine_pil = Image.fromarray((np.clip(shine, 0.0, 1.0) * 255).astype(np.uint8))
    b1 = np.array(shine_pil.filter(ImageFilter.GaussianBlur(radius=3)), dtype=np.float32) / 255.0
    b2 = np.array(shine_pil.filter(ImageFilter.GaussianBlur(radius=9)), dtype=np.float32) / 255.0
    b3 = np.array(shine_pil.filter(ImageFilter.GaussianBlur(radius=20)), dtype=np.float32) / 255.0
    bloom = b1 * 0.44 + b2 * 0.38 + b3 * 0.28

    composed = np.clip(dotted + haze * 0.15 + bloom * 0.84, 0.0, 1.0)
    frame_rgba = Image.fromarray((composed * 255).astype(np.uint8)).convert("RGBA")

    # 9. Minimalist Terminal HUD Overlay (Hybrid Opsi 1)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    f_title, f_sub, f_hud = fonts

    # Subtle top & bottom gradient scrims for crisp legibility
    for y in range(0, 36):
        alpha = int(125 * (1.0 - y / 36.0))
        draw.line([(0, y), (W, y)], fill=(10, 6, 8, alpha))
    for y in range(H - 56, H):
        alpha = int(195 * ((y - (H - 56)) / 56.0))
        draw.line([(0, y), (W, y)], fill=(10, 6, 8, alpha))

    # Thin outer architectural Warm Noir frame + golden corner ticks
    draw.rectangle([(0, 0), (W - 1, H - 1)], outline=(140, 42, 46, 150), width=1)
    corner_col = (240, 192, 104, 220)
    cl = 14
    for (x0, y0, dx, dy) in [
        (0, 0, cl, cl),
        (W - 1, 0, -cl, cl),
        (0, H - 1, cl, -cl),
        (W - 1, H - 1, -cl, -cl),
    ]:
        draw.line([(x0, y0), (x0 + dx, y0)], fill=corner_col, width=2)
        draw.line([(x0, y0), (x0, y0 + dy)], fill=corner_col, width=2)

    # Top-left title tag
    draw.text((22, 13), HUD_TOP_LEFT, font=f_hud, fill=(242, 224, 188, 210))

    # Top-right pulsing live dot + timer
    dot_alpha = int(145 + 110 * (0.5 + 0.5 * math.sin(tau * 2.0)))
    draw.ellipse([(W - 122, 16), (W - 114, 24)], fill=(248, 196, 92, dot_alpha))
    draw.text((W - 107, 13), f"stage  {t_sec:05.2f}s", font=f_hud, fill=(242, 224, 188, 225))

    # Bottom-left identity + role
    draw.text((20, H - 41), HUD_NAME, font=f_title, fill=(255, 236, 190, 248))
    draw.text((104, H - 32), HUD_TAGLINE, font=f_sub, fill=(234, 198, 142, 224))

    # Bottom-right live telemetry (inspired by lakeside.py HUD)
    sign = "+" if sway_deg >= 0 else "-"
    hud_right = f"motes {active_motes:02d}   sway {sign}{abs(sway_deg):.1f}°   {FPS} fps"
    bbox = draw.textbbox((0, 0), hud_right, font=f_hud)
    tw = bbox[2] - bbox[0]
    draw.text((W - tw - 20, H - 31), hud_right, font=f_hud, fill=(218, 178, 126, 208))

    return Image.alpha_composite(frame_rgba, overlay).convert("RGB")


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    nx = xx / PW
    ny = yy / PH
    bayer = build_bayer_grid(PH, PW)
    dot_mask = build_dot_mask(PH, PW, SCALE)
    motes = init_motes(seed=42, count=NUM_MOTES)
    fonts = (
        load_monospace_font(24),
        load_monospace_font(12),
        load_monospace_font(11),
    )

    print(f"Rendering {NUM_FRAMES} frames ({W}x{H} @ {FPS} fps, {LOOP_SECONDS}s seamless loop)...")
    rgb_frames: list[Image.Image] = []
    for idx in range(NUM_FRAMES):
        rgb_frames.append(render_frame(idx, nx, ny, bayer, dot_mask, motes, fonts))

    # Save crisp static preview of peak frame
    preview_path = ASSETS_DIR / "banner-preview.png"
    rgb_frames[NUM_FRAMES // 4].save(preview_path, optimize=True)

    # Build a shared global palette across sampled frames so colors never flicker
    sample_indices = np.linspace(0, NUM_FRAMES - 1, 6, dtype=int)
    sample_strip = Image.new("RGB", (W, H * len(sample_indices)))
    for i, f_idx in enumerate(sample_indices):
        sample_strip.paste(rgb_frames[int(f_idx)], (0, i * H))
    global_pal = sample_strip.quantize(colors=PALETTE_COLORS, method=Image.Quantize.MEDIANCUT)
    palette_data = global_pal.getpalette()
    # Reserve index PALETTE_COLORS for delta transparency
    trans_idx = PALETTE_COLORS

    # Quantize every frame against the unified palette
    pal_arrays = [
        np.array(f.quantize(palette=global_pal, dither=Image.Dither.NONE), dtype=np.uint8)
        for f in rgb_frames
    ]

    # Delta-compress frames 1..N-1: pixels identical to previous frame become transparent
    optimized_frames: list[Image.Image] = []
    for idx, arr in enumerate(pal_arrays):
        if idx == 0:
            delta = arr
        else:
            same = arr == pal_arrays[idx - 1]
            delta = np.where(same, trans_idx, arr).astype(np.uint8)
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
    print(f"Saved animated banner: {gif_path} ({size_mb:.2f} MB)")
    print(f"Saved static preview : {preview_path}")


if __name__ == "__main__":
    main()
