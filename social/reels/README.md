# NOSTALGIA.EXE: original reel

Physical-memory revision prepared: 2026-12-06.

- **Output:** 20 second vertical 1080x1920 H.264/AAC MP4 with original procedural audio.
- **Hook:** "EVERY INDIAN HOME HAD THIS BOX..."
- **Reveal:** an old biscuit tin opens to buttons, thread and old coins.
- **Payoff:** "NEVER BISCUITS. ALWAYS CHILDHOOD."
- **Style:** warm early-2000s Indian-home memory, physical object motion, yellow headline treatment.
- **Rights:** fully procedural graphics and synthesized sound. No external photos, logos, songs, voice clones, stock footage or user identity.
- **Truthfulness:** this Reel is procedural animation, not a diffusion-model video render.

## Reproduce locally

Install Python 3.12, ffmpeg and ffprobe. Then:

```bash
python -m pip install "Pillow==11.3.0" "numpy==2.3.5"
python social/reels/render_nostalgia.py
```

The render creates files in `artifacts/` by default. Set `NOSTALGIA_OUTPUT_DIR` to change the output directory. The GitHub workflow captures the MP4, thumbnail and ffprobe validation as downloadable CI artifacts.

## Publishing boundary

Review the exact 20 second MP4, thumbnail, title and original sound before social scheduling. Passing ffprobe proves format, not creative approval. Do not equate a generated MP4 with an Instagram or Facebook post. Live publishing remains separately gated behind an approved media file, durable public HTTPS media URL and valid Meta credentials.

## Next

Once the owner approves this exact render, persist the approved MP4 to a durable public HTTPS host and run the Meta publisher in dry mode before any live post.
