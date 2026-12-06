# NOSTALGIA.EXE: original reel

Production-format revision prepared: 2026-12-06.

- **Output:** 20 second vertical 1080x1920 H.264/AAC MP4 with its own synth audio.
- **Hook:** "REMEMBER WHEN THE INTERNET FELT LIKE MAGIC?" with a bright yellow headline treatment.
- **Payoff:** "THE INTERNET NEVER LEFT. WE JUST GREW UP."
- **Style:** cybercafe CRT / perspective grid / bright yellow headline.
- **Rights:** fully procedural graphics and original synthesized sound. No external photos, logos, songs, voice clones, or user identity.
- **Truthfulness:** this reel is procedural animation, **not** a diffusion/AI-video model rendering.

## Reproduce locally

Install Python 3.12, ffmpeg and ffprobe. Then:

```bash
python -m pip install "Pillow==11.3.0" "numpy==2.3.5"
python social/reels/render_nostalgia.py
```

The render creates files in `artifacts/` by default; set `NOSTALGIA_OUTPUT_DIR` to change output directory. The GitHub workflow captures an MP4, thumbnail and ffprobe validation as downloadable CI artifacts.

## Publishing boundary

Review the exact 20 second MP4, thumbnail, title and original sound before social scheduling. A passing ffprobe check is technical validation, not creative approval. Do not equate a generated MP4 with Buffer delivery or a published Instagram/Facebook/X reel. Third-party platform accounts are not connected by this script.

## Next

A model-generated clip requires an eligible GPU or authorized hosted video model. See `docs/AI_VIDEO_LAB_MASTER_PLAN.md`; don't mark the AI render milestone complete based on this procedural video.
