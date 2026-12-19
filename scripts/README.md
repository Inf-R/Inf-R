# Generator & Deployment Guide (`Inf-R/Inf-R`)

## 1. Regenerating Visual Assets

Requires Python 3.10+ with `numpy` and `Pillow`:

```bash
pip install numpy pillow
python scripts/generate_banner.py   # Rebuilds assets/banner.gif & banner-preview.png
python scripts/generate_svgs.py     # Rebuilds all Warm Noir animated SVG components
```

You can edit HUD labels (`HUD_NAME`, `HUD_TAGLINE`) at the top of `scripts/generate_banner.py`, or edit project cards/skills inside `scripts/generate_svgs.py`.

## 2. Publishing to Your GitHub Profile (`Inf-R/Inf-R`)

1. Update the Email and LinkedIn links near the bottom of `README.md` (`#contact` section).
2. Copy or push all files in this directory (`README.md`, `assets/`, `scripts/`, `.github/`) to the `main` branch of your special profile repository: **`https://github.com/Inf-R/Inf-R`**.
3. Enable GitHub Actions write permissions so Connect Four can update `README.md` automatically:
   - Open `https://github.com/Inf-R/Inf-R/settings/actions`
   - Under **Workflow permissions**, select **Read and write permissions** and click **Save**.
4. Test Connect Four by clicking column **4** on your GitHub profile and clicking **Submit new issue**. Within ~30 seconds, the bot will drop a Gold disc (`🟡`), close the issue, and redraw the board on your profile!
