# Persona 3 Reload In-Game UI Profile — `Inf-R`

## Regenerating Assets

Requires Python 3.10+ with `Pillow`:

```bash
pip install pillow
python scripts/build_p3r_game.py
```

All generated SVGs are output to `assets/p3r_game/`.
Raw character illustrations live locally in `assets/p3r_game/raw/` (git-ignored) and are embedded as optimized JPEG data URIs inside the animated SVG screens (`hero_monorail.svg`, `menu_dive.svg`, `status_screen.svg`).
