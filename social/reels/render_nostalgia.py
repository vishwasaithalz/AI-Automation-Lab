#!/usr/bin/env python3
"""Original 20s 9:16 NOSTALGIA.EXE reel with self-composed synth audio.

No stock footage, copyrighted music, external AI API, tokens, or paid GPU.
The procedural working canvas is 540x960 for CI efficiency and ffmpeg scales
the final H.264/AAC deliverable to 1080x1920.
Install: python -m pip install Pillow==11.3.0 numpy
Requires ffmpeg and ffprobe on PATH.
"""
import math
import json
import os
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DURATION = 540, 960, 24, 20
OUTPUT_W, OUTPUT_H = 1080, 1920
OUT = Path(os.environ.get("NOSTALGIA_OUTPUT_DIR", "artifacts"))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
YELLOW, CYAN = (255, 225, 75), (85, 232, 227)

# Every scheduled episode uses distinct original copy and its own caption.
# Default without NOSTALGIA_EPISODE preserves the earlier single-video preview.
EPISODE = int(os.environ.get("NOSTALGIA_EPISODE", "0"))
THEMES = json.loads((Path(__file__).parent / "themes.json").read_text(encoding="utf-8"))["episodes"]
if EPISODE < 0 or EPISODE > len(THEMES):
    raise ValueError("NOSTALGIA_EPISODE must be between 0 and " + str(len(THEMES)))
TOPIC = THEMES[EPISODE - 1] if EPISODE else None


def font(size, regular=False):
    return ImageFont.truetype(MONO if regular else FONT, size)


def headline(draw, text, y, size, color=YELLOW):
    f = font(size)
    for n, line in enumerate(text.split("\n")):
        bound = draw.textbbox((0, 0), line, font=f)
        x = (W - (bound[2] - bound[0])) // 2
        yy = y + n * (size + 7)
        draw.text((x + 3, yy + 4), line, fill=(0, 0, 0), font=f)
        draw.text((x, yy), line, fill=color, font=f)


def frame_image(frame):
    t = frame / FPS
    yy, xx = np.mgrid[:H, :W]
    wave_field = 8 * np.sin(yy * .005 + t * 1.9) + 9 * np.cos(xx * .012 - t * 2.5)
    noise = np.random.default_rng(frame).normal(0, 4, (H, W))
    r = np.clip(9 + (yy / H) * 22 + wave_field * .6 + noise, 0, 255).astype("uint8")
    g = np.clip(12 + (yy / H) * 15 + wave_field * .2 + noise * .7, 0, 255).astype("uint8")
    b = np.clip(31 + (yy / H) * 34 + wave_field * .8 + noise * .7, 0, 255).astype("uint8")
    rgb = np.stack((r, g, b), axis=-1)
    rgb[::4] = (rgb[::4] * .6).astype("uint8")

    im = Image.fromarray(rgb, "RGB")
    d = ImageDraw.Draw(im)

    horizon = 610
    d.line((25, horizon, W - 25, horizon), fill=(39, 95, 112), width=2)
    for j in range(-6, 7):
        d.line((W // 2, horizon, (j + 6) * W // 8 - 120, H), fill=(28, 64, 79), width=2)
    for j in range(14):
        yg = int(horizon + ((j / 14) ** 1.75) * (H - horizon) + (t * 10) % (H - horizon) / 16)
        d.line((25, yg, W - 25, yg), fill=(24, 61, 76), width=1)

    for i in range(30):
        x = int((i * 113 + frame * (i % 3 + 1)) % W)
        y = int((i * 181 + frame * (i % 4 + 1)) % H)
        d.rectangle((x, y, x + 2, y + 2), fill=(68, 111, 137))

    d.rectangle((20, 22, W - 20, H - 22), outline=(90, 128, 139), width=2)
    d.line((20, 73, W - 20, 73), fill=(71, 116, 119), width=2)
    d.text((40, 41), "NOSTALGIA.EXE", font=font(20), fill=CYAN)
    d.text((381, 43), "[LIVE]", font=font(17), fill=YELLOW)
    d.text((40, 904), "V2.0  //  NO MEMORY LOST", font=font(14, True), fill=(152, 192, 197))
    d.text((40, 875), "ORIGINAL MOTION + ORIGINAL AUDIO", font=font(12, True), fill=(111, 156, 164))

    if t < 2.0:
        headline(d, "BOOTING\nYOUR MEMORIES", 210, 34)
        headline(d, "PLEASE STAND BY_", 420, 18, CYAN)
    elif t < 6.0:
        headline(d, TOPIC["hook"] if TOPIC else "REMEMBER\nWHEN THE\nINTERNET FELT\nLIKE MAGIC?", 170, 35)
        headline(d, "2000S MODE: ACTIVATED", 468, 17, CYAN)
    elif t < 10.0:
        headline(d, TOPIC["scene"] if TOPIC else "CYBER CAFE\nONE HOUR\nPURE MAGIC", 205, 34)
        headline(d, "NO INFINITE SCROLL.", 465, 17, CYAN)
    elif t < 14.0:
        headline(d, "CONNECTING\nTO THE PAST...", 230, 35)
        percent = int(4 + (t - 10.0) / 4.0 * 96)
        d.rounded_rectangle((64, 452, 476, 481), radius=7, outline=CYAN, width=3)
        d.rectangle((72, 459, 72 + int(392 * min(100, percent) / 100), 474), fill=YELLOW)
        headline(d, f"{percent:02d}% COMPLETE", 502, 18, CYAN)
    elif t < 17.5:
        headline(d, TOPIC["contrast"] if TOPIC else "WE DIDN'T HAVE\nFAST INTERNET.", 215, 32)
        headline(d, "WE HAD STORIES.", 400, 26, CYAN)
    else:
        headline(d, TOPIC["payoff"] if TOPIC else "THE INTERNET\nNEVER LEFT.", 210, 35)
        headline(d, "WE JUST GREW UP.", 390, 21, CYAN)
        headline(d, "FOLLOW FOR\nTHE MEMORIES", 700, 22)

    if frame % 41 in (7, 8):
        glitch_y = int(120 + (frame * 13) % 440)
        d.rectangle((23, glitch_y, W - 23, glitch_y + 3), fill=(106, 60, 121))

    return im


def make_audio(path):
    rate = 32000
    samples = np.zeros(rate * DURATION, dtype=np.float64)
    notes = [220, 277.18, 329.63, 440, 329.63, 277.18, 246.94, 220]

    for k in range(DURATION * 2):
        start = int(k * .5 * rate)
        length = int(.43 * rate)
        tt = np.arange(length) / rate
        env = np.minimum(1, tt / .025) * np.exp(-tt * 4.6)
        root = notes[k % len(notes)]
        tone = np.sin(2 * np.pi * root * tt) * .55 + np.sin(2 * np.pi * root * 2 * tt) * .2
        samples[start:start + length] += env * tone * .27

        kick_len = int(.15 * rate)
        kick_t = np.arange(kick_len) / rate
        hz = 80 + (k % 2) * 35
        samples[start:start + kick_len] += (
            np.sin(2 * np.pi * (hz * kick_t + 48 * kick_t * (1 - kick_t / .15)))
            * np.exp(-kick_t * 32)
            * .21
        )

    tt = np.arange(rate * DURATION) / rate
    samples += .045 * (
        np.sin(2 * np.pi * 110 * tt) + .5 * np.sin(2 * np.pi * 165 * tt)
    ) * np.sin(np.pi * tt / DURATION)

    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes((np.clip(samples, -.9, .9) * 32767).astype("<i2").tobytes())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    soundtrack = OUT / "nostalgia_exe_original_audio.wav"
    video = OUT / "nostalgia_exe_original_reel.mp4"
    thumbnail = OUT / "nostalgia_exe_thumbnail.png"
    make_audio(soundtrack)

    args = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{W}x{H}",
        "-framerate", str(FPS), "-i", "pipe:0", "-i", str(soundtrack),
        "-vf", f"scale={OUTPUT_W}:{OUTPUT_H}:flags=lanczos",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", "-t", str(DURATION), str(video),
    ]
    process = subprocess.Popen(args, stdin=subprocess.PIPE)
    try:
        for i in range(FPS * DURATION):
            process.stdin.write(frame_image(i).tobytes())
    finally:
        process.stdin.close()

    if process.wait() != 0:
        raise RuntimeError("ffmpeg render failed")

    frame_image(int(FPS * 18.2)).resize((OUTPUT_W, OUTPUT_H), Image.Resampling.LANCZOS).save(thumbnail)
    if TOPIC:
        receipt = {
            "episode": TOPIC["index"],
            "title": TOPIC["title"],
            "caption": (TOPIC["caption"] + " #NostalgiaEXE #2000sKids #IndianNostalgia #Throwback"),
            "kind": "original procedural motion with synthesized sound",
            "video": video.name,
            "approval": "queue only when verified Buffer authorization and exact channels are available"
        }
        (OUT / "nostalgia_episode.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print(f"Rendered {video} ({video.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
