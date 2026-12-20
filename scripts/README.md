# Persona 3 Reload (S.E.E.S. / Dark Hour) Profile Generator — `Inf-R`

## 1. Regenerating Visual Assets

Requires Python 3.10+ with `numpy` and `Pillow`:

```bash
pip install numpy pillow
python scripts/generate_banner.py   # Rebuilds assets/banner.gif & banner-preview.png
python scripts/generate_svgs.py     # Rebuilds all Persona 3 Reload animated SVGs
```

You can edit HUD labels (`HUD_TAG`, `HUD_NAME`, `HUD_TAGLINE`) at the top of `scripts/generate_banner.py`, or edit status info, Social Stats, skill loadout slots, and project cards inside `scripts/generate_svgs.py`.

## 2. Publishing to GitHub (`https://github.com/Inf-R/Inf-R`)

```powershell
cd d:\Project\Ascii_Github
git init -b main
git remote add origin https://github.com/Inf-R/Inf-R.git
git fetch origin
git reset --soft origin/main
git add .
git commit -m "feat: Persona 3 Reload Dark Hour GitHub profile README"
git push -u origin main
```

No GitHub Actions setup or workflow permissions are required — everything runs natively via optimized animated GIF & CSS-animated SVGs!
